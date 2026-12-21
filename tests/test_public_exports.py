from pathlib import Path

import pytiled_parser
from pytiled_parser import LayerGroup, ObjectLayer, Tile, parse_map
from pytiled_parser import tiled_object
from pytiled_parser.tileset import Tile as TilesetTile


def test_object_layer_types_are_public_exports():
    for name in (
        "Ellipse",
        "Point",
        "Polygon",
        "Polyline",
        "Rectangle",
        "Text",
        "TiledObject",
    ):
        assert name in pytiled_parser.__all__
        assert getattr(pytiled_parser, name) is getattr(tiled_object, name)

    from pytiled_parser import TileObject, TiledObject

    assert "TileObject" in pytiled_parser.__all__
    assert TileObject is tiled_object.Tile
    assert Tile is TilesetTile

    path = (
        Path(__file__).parent
        / "test_data"
        / "layer_tests"
        / "all_layer_types"
        / "map.json"
    )
    layers = parse_map(path).layers
    group = next(layer for layer in layers if isinstance(layer, LayerGroup))
    objects = next(layer for layer in group.layers if isinstance(layer, ObjectLayer))
    assert objects.tiled_objects
    assert all(isinstance(obj, TiledObject) for obj in objects.tiled_objects)
