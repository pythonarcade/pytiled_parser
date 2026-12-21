# Render a Tiled map with Pyglet

From the repository root, run these commands in a virtual environment:

```sh
python -m pip install -e . "pyglet>=2,<3"
python examples/pyglet/view_map.py
```

A window shows the same bundled garden map as the [Pygame example](../pygame/README.md).
Press Escape or close the window to quit. Pyglet is only needed for this example.

`parse_map()` reads the map and its tileset metadata. The viewer skips empty
cells (GID 0), takes regions from the shared spritesheet, and reverses Tiled's
top-down coordinates for Pyglet. Ordered sprite groups preserve the layer
order. The example only supports the sample's finite orthogonal map, flat tile
layers, and one embedded spritesheet with unflipped, map-sized tiles.
