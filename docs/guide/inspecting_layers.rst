Inspecting map layers
=====================

A parsed map keeps its layers in the order they appear in Tiled. A group is a
layer too: its children are in its own ``layers`` list, not in the top-level
list. Walk the lists recursively to keep that order. Avoid using layer names
as dictionary keys unless you know they are unique.

Save the following as ``inspect_layers.py``, then run it with the path to a
TMX or JSON map. The script prints what each layer contains; it does not
render the map.

.. code-block:: python

    import sys
    from pathlib import Path

    from pytiled_parser import ImageLayer, LayerGroup, ObjectLayer, TileLayer, parse_map

    def inspect_layers(layers, depth=0):
        for layer in layers:
            label = "  " * depth + layer.name
            if isinstance(layer, LayerGroup):
                print(f"{label}: group")
                inspect_layers(layer.layers or (), depth + 1)
            elif isinstance(layer, TileLayer):
                if layer.data is None:
                    print(f"{label}: tile chunks={len(layer.chunks or ())}")
                else:
                    total = sum(len(row) for row in layer.data)
                    filled = sum(gid != 0 for row in layer.data for gid in row)
                    print(f"{label}: {filled}/{total} tiles filled")
            elif isinstance(layer, ObjectLayer):
                print(f"{label}: objects={len(layer.tiled_objects)}")
            elif isinstance(layer, ImageLayer):
                print(f"{label}: image {layer.image.name}")

    if len(sys.argv) != 2:
        raise SystemExit("Usage: python inspect_layers.py MAP_PATH")

    tiled_map = parse_map(Path(sys.argv[1]))
    inspect_layers(tiled_map.layers)

On a finite tile layer, ``layer.data[y][x]`` is a global tile ID. A zero means
the cell is empty. Infinite maps instead store tiles in chunks, each with
its own coordinates and rows of tile IDs. Object layers expose
``tiled_objects``; image layers expose an image path, not pixel data. If
you render the map, interpret visibility and group offsets separately.

Try it on the project's test maps from the repository root:

.. code-block:: console

    $ python inspect_layers.py tests/test_data/layer_tests/all_layer_types/map.json
    $ python inspect_layers.py tests/test_data/layer_tests/group_layer_order/map.json
    $ python inspect_layers.py tests/test_data/map_tests/external_tileset_dif_dir/map.json

The first map has tile, image, and grouped object layers. The second has
an empty nested group, which is printed at the correct depth without
adding any children. The third prints ``Layer 1: 4/48 tiles filled``,
leaving 44 empty cells.
