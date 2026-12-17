"""Tests for maps"""

import importlib.util
import json
import os
import xml.etree.ElementTree as etree
from pathlib import Path

import pytest

from pytiled_parser import UnknownFormat, parse_json_map, parse_map, parse_tmx_map
from pytiled_parser.common_types import OrderedPair, Size

TESTS_DIR = Path(os.path.dirname(os.path.abspath(__file__)))
TEST_DATA = TESTS_DIR / "test_data"
MAP_TESTS = TEST_DATA / "map_tests"

ALL_MAP_TESTS = [
    MAP_TESTS / "external_tileset_dif_dir",
    MAP_TESTS / "no_layers",
    MAP_TESTS / "no_background_color",
    MAP_TESTS / "hexagonal",
    MAP_TESTS / "embedded_tileset",
    MAP_TESTS / "template",
    MAP_TESTS / "cross_format_tileset",
    MAP_TESTS / "special_do_not_resave_from_tiled",
]

JSON_INVALID_TILESET = MAP_TESTS / "json_invalid_tileset"


def fix_object(my_object):
    my_object.coordinates = OrderedPair(
        round(my_object.coordinates[0], 3), round(my_object.coordinates[1], 3)
    )
    my_object.size = Size(round(my_object.size[0], 4), round(my_object.size[1], 4))


def fix_tileset(tileset):
    tileset.version = None
    tileset.tiled_version = None
    if tileset.tiles:
        for tile in tileset.tiles.values():
            if tile.objects:
                for my_object in tile.objects.tiled_objects:
                    fix_object(my_object)


def fix_layer(layer):
    for tiled_object in layer.tiled_objects:
        fix_object(tiled_object)


def fix_map(map):
    map.map_file = None
    map.version = None
    map.tiled_version = None
    for layer in [layer for layer in map.layers if hasattr(layer, "tiled_objects")]:
        fix_layer(layer)

    for tileset in map.tilesets.values():
        fix_tileset(tileset)


@pytest.mark.parametrize("parser_type", ["json", "tmx"])
@pytest.mark.parametrize("map_test", ALL_MAP_TESTS)
def test_map_integration(parser_type, map_test):
    # it's a PITA to import like this, don't do it
    # https://stackoverflow.com/a/67692/1342874
    spec = importlib.util.spec_from_file_location("expected", map_test / "expected.py")
    expected = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(expected)

    if parser_type == "json":
        raw_maps_path = map_test / "map.json"
    elif parser_type == "tmx":
        raw_maps_path = map_test / "map.tmx"

    casted_map = parse_map(raw_maps_path)

    # file detection when running from unit tests is broken
    expected.EXPECTED.map_file = casted_map.map_file

    # who even knows what/how/when the gods determine what the
    # version values in maps/tileset files are, so we're just not
    # gonna check them, because they don't make sense anyways.
    #
    # Yes the values could be set to None in the expected objects
    # directly, but alas, this is just test code that's already stupid fast
    # and I'm lazy because there's too many of them already existing.
    #
    # This also adjusts the map_file parameter since that can't be known
    # in a way that is valid for the tests.
    fix_map(expected.EXPECTED)
    fix_map(casted_map)
    assert casted_map == expected.EXPECTED


@pytest.mark.parametrize("map_test", ALL_MAP_TESTS)
@pytest.mark.parametrize("parser_type", ["json", "tmx"])
def test_parse_loaded_map(map_test, parser_type):
    source = map_test / ("map." + parser_type)
    # Only the external tilesets and templates should need to exist on disk.
    path = map_test / "unsaved.map"
    expected = parse_map(source)
    expected.map_file = path

    if parser_type == "json":
        data = json.loads(source.read_text(encoding="utf-8"))
        parse = parse_json_map
        serialize = json.dumps
    else:
        data = etree.parse(source).getroot()
        parse = parse_tmx_map
        serialize = etree.tostring

    original = serialize(data)
    assert parse(data, path) == expected
    assert serialize(data) == original


def test_loaded_json_preserves_legacy_tiles():
    source = MAP_TESTS / "embedded_tileset" / "map.json"
    data = json.loads(source.read_text(encoding="utf-8"))
    data["tilesets"][0]["tiles"] = {"2": {}}

    result = parse_json_map(data, source)
    assert result.tilesets[1].tiles[2].id == 2
    assert data["tilesets"][0]["tiles"] == {"2": {}}


def test_loaded_tmx_preserves_unnamed_layer():
    source = MAP_TESTS / "no_layers" / "map.tmx"
    data = etree.parse(source).getroot()
    layer = etree.SubElement(data, "objectgroup")

    result = parse_tmx_map(data, source)
    assert result.layers[0].name == ""
    assert "name" not in layer.attrib


def test_json_invalid_tileset():
    raw_map_path = JSON_INVALID_TILESET / "map.json"

    with pytest.raises(UnknownFormat):
        parse_map(raw_map_path)
