"""Display the bundled finite orthogonal Tiled map with Pygame."""

from pathlib import Path

import pygame

from pytiled_parser import TiledMap, TileLayer, parse_map

MAP_PATH = Path(__file__).resolve().parents[1] / "assets" / "garden.tmj"
SCALE = 8


def render_map(tiled_map: TiledMap) -> pygame.Surface:
    """Draw the sample map's visible tile layers in their original order."""
    tile_width, tile_height = map(int, tiled_map.tile_size)
    columns, rows = map(int, tiled_map.map_size)
    image = pygame.Surface((columns * tile_width, rows * tile_height))
    image.fill(tiled_map.background_color or (29, 37, 47))

    # The sample uses one embedded spritesheet with map-sized tiles.
    ((first_gid, tileset),) = tiled_map.tilesets.items()
    if tileset.image is None:
        raise ValueError("The example needs a spritesheet tileset.")
    spritesheet = pygame.image.load(str(tiled_map.map_file.parent / tileset.image))

    for layer in tiled_map.layers:
        if not isinstance(layer, TileLayer) or not layer.visible or layer.data is None:
            continue
        for y, row in enumerate(layer.data):
            for x, gid in enumerate(row):
                if gid == 0:  # Tiled reserves 0 for an empty cell.
                    continue
                sheet_row, sheet_column = divmod(gid - first_gid, tileset.columns)
                source = pygame.Rect(
                    tileset.margin + sheet_column * (tile_width + tileset.spacing),
                    tileset.margin + sheet_row * (tile_height + tileset.spacing),
                    tile_width,
                    tile_height,
                )
                image.blit(spritesheet, (x * tile_width, y * tile_height), source)

    return image


def main() -> None:
    pygame.display.init()
    try:
        image = render_map(parse_map(MAP_PATH))
        size = (image.get_width() * SCALE, image.get_height() * SCALE)
        window = pygame.display.set_mode(size)
        pygame.display.set_caption("PyTiled Parser: Garden")
        window.blit(pygame.transform.scale(image, size), (0, 0))
        pygame.display.flip()

        while True:
            event = pygame.event.wait()
            if event.type == pygame.QUIT or (
                event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
            ):
                break
    finally:
        pygame.display.quit()


if __name__ == "__main__":
    main()
