.. _tileset_api:

Tileset
=======

This module provides an interface for Tilesets and the various objects they contain.

Also see `Tiled's Docs for Editing Tilesets <https://doc.mapeditor.org/en/stable/manual/editing-tilesets/>`_
and the `TMX Reference <https://doc.mapeditor.org/en/stable/reference/tmx-map-format/#tileset>`_
and `JSON Reference <https://doc.mapeditor.org/en/stable/reference/json-map-format/#tileset>`_

Loading a standalone tileset
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Use ``parse_tileset`` to read a TSX or JSON tileset without loading a map.
The returned ``Tileset`` contains metadata such as the tile dimensions and
count. To inspect a tileset as it appears in a map, use the entry in
``TiledMap.tilesets`` instead: a standalone tileset starts at global tile ID
1, but a map assigns its own starting ID.

.. autofunction:: pytiled_parser.parse_tileset

For example, from the repository root:

.. code-block:: python

    from pathlib import Path

    from pytiled_parser import parse_tileset

    tileset = parse_tileset(Path("tests/test_data/tilesets/image/tileset.tsx"))
    print(tileset.name, tileset.tile_width, tileset.tile_height, tileset.tile_count)

This prints ``tile_set_image 32 32 48``. Passing the adjacent ``tileset.json``
file gives the same values.

Tileset
^^^^^^^

.. autoclass:: pytiled_parser.tileset.Tileset

Tile
^^^^

.. autoclass:: pytiled_parser.tileset.Tile

Transformations
^^^^^^^^^^^^^^^

.. autoclass:: pytiled_parser.tileset.Transformations

Frame
^^^^^

.. autoclass:: pytiled_parser.tileset.Frame

Grid
^^^^

.. autoclass:: pytiled_parser.tileset.Grid