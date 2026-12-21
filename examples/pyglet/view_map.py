"""Display the bundled finite orthogonal Tiled map with Pyglet."""

from pathlib import Path

import pyglet
from pyglet import gl

from pytiled_parser import TiledMap, TileLayer, parse_map

MAP_PATH = Path(__file__).resolve().parents[1] / "assets" / "garden.tmj"
SCALE = 8


class GardenWindow(pyglet.window.Window):
    """Draw the sample map's visible tile layers in their original order."""

    def __init__(self, tiled_map: TiledMap) -> None:
        tile_width, tile_height = map(int, tiled_map.tile_size)
        columns, rows = map(int, tiled_map.map_size)
        super().__init__(
            width=columns * tile_width * SCALE,
            height=rows * tile_height * SCALE,
            caption="PyTiled Parser: Garden",
        )

        color = tiled_map.background_color or (29, 37, 47, 255)
        gl.glClearColor(*(channel / 255 for channel in color))

        # The sample uses one embedded spritesheet with map-sized tiles.
        ((first_gid, tileset),) = tiled_map.tilesets.items()
        if tileset.image is None:
            raise ValueError("The example needs a spritesheet tileset.")
        atlas = pyglet.image.load(
            str(tiled_map.map_file.parent / tileset.image)
        ).get_texture()
        atlas.bind()
        gl.glTexParameteri(atlas.target, gl.GL_TEXTURE_MAG_FILTER, gl.GL_NEAREST)

        self.batch = pyglet.graphics.Batch()
        self.sprites = []
        tiles = {}
        for order, layer in enumerate(tiled_map.layers):
            if (
                not isinstance(layer, TileLayer)
                or not layer.visible
                or layer.data is None
            ):
                continue
            group = pyglet.graphics.Group(order=order)
            for y, row in enumerate(layer.data):
                for x, gid in enumerate(row):
                    if gid == 0:  # Tiled reserves 0 for an empty cell.
                        continue
                    if gid not in tiles:
                        sheet_row, sheet_column = divmod(
                            gid - first_gid, tileset.columns
                        )
                        left = tileset.margin + sheet_column * (
                            tile_width + tileset.spacing
                        )
                        top = tileset.margin + sheet_row * (
                            tile_height + tileset.spacing
                        )
                        tiles[gid] = atlas.get_region(
                            left,
                            atlas.height - top - tile_height,
                            tile_width,
                            tile_height,
                        )

                    # Tiled counts rows from the top; Pyglet starts at the bottom.
                    sprite = pyglet.sprite.Sprite(
                        tiles[gid],
                        x=x * tile_width * SCALE,
                        y=(rows - y - 1) * tile_height * SCALE,
                        batch=self.batch,
                        group=group,
                    )
                    sprite.scale = SCALE
                    self.sprites.append(sprite)

    def on_draw(self) -> None:
        self.clear()
        self.batch.draw()


def main() -> None:
    window = GardenWindow(parse_map(MAP_PATH))
    try:
        pyglet.app.run()
    finally:
        window.close()


if __name__ == "__main__":
    main()
