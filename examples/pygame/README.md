# Render a Tiled map with Pygame

From the repository root, run these commands in a virtual environment:

```sh
python -m pip install -e . pygame
python examples/pygame/view_map.py
```

A window shows the bundled garden map. Press Escape or close the window to quit.
Pygame is only needed for this example.

`parse_map()` loads `garden.tmj`. The script draws the visible tile layers in
order, skips empty cells (GID 0), and subtracts the tileset's first GID to find
each tile in `garden.ppm`. The map and its tiny spritesheet are included, so
there is nothing to download separately.

This intentionally renders only what the sample uses: a finite orthogonal map,
flat tile layers, and one embedded spritesheet with unflipped, map-sized tiles.
It isn't a general-purpose Tiled renderer.
