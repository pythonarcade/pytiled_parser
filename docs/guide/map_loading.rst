Loading A Map
=============

To load a file from disk, pass its path to :func:`pytiled_parser.parse_map`.
The parser detects the format from the file contents.

If an editor has already loaded the map, you can parse its current contents
without saving it first. For a JSON map, pass the decoded dictionary to
:func:`pytiled_parser.parse_json_map`.

.. code-block:: python

    import json
    from pathlib import Path

    import pytiled_parser


    def load_json_level(text):
        data = json.loads(text)
        return pytiled_parser.parse_json_map(data, Path("maps/level.tmj"))

For a TMX map, pass the root element to :func:`pytiled_parser.parse_tmx_map`.

.. code-block:: python

    import xml.etree.ElementTree as etree
    from pathlib import Path

    import pytiled_parser


    def load_tmx_level(text):
        root = etree.fromstring(text)
        return pytiled_parser.parse_tmx_map(root, Path("maps/level.tmx"))

The path becomes ``TiledMap.map_file``. In both examples, a tileset referenced
as ``tiles/ground.tsx`` is read from ``maps/tiles/ground.tsx``. External tilesets
and object templates must still be available on disk.
