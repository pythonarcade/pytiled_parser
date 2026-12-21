from pathlib import Path

import pytest

from pytiled_parser import parse_map, parse_tileset


@pytest.mark.parametrize(
    "fixture, map_file, gid, source",
    [
        ("external_tileset_dif_dir", "map.json", 1, "tileset/tileset.json"),
        ("external_tileset_dif_dir", "map.tmx", 1, "tileset/tileset.tsx"),
        ("cross_format_tileset", "map.json", 1, "tileset.tsx"),
        ("cross_format_tileset", "map.tmx", 1, "tileset.json"),
        ("template", "map.json", 50, "tile_set_single_image.json"),
        ("template", "map.tmx", 50, "tile_set_single_image.tsx"),
        ("embedded_tileset", "map.json", 1, None),
        ("embedded_tileset", "map.tmx", 1, None),
    ],
)
def test_map_tileset_source(monkeypatch, fixture, map_file, gid, source):
    maps = Path(__file__).parent / "test_data" / "map_tests"
    monkeypatch.chdir(maps)
    tileset = parse_map(Path(fixture) / map_file).tilesets[gid]
    assert tileset.tileset_file == ((maps / fixture / source) if source else None)


@pytest.mark.parametrize("filename", ["tileset.json", "tileset.tsx"])
def test_standalone_tileset_source(monkeypatch, filename):
    directory = Path(__file__).parent / "test_data" / "tilesets" / "image"
    monkeypatch.chdir(directory)
    assert parse_tileset(Path(filename)).tileset_file == directory / filename
