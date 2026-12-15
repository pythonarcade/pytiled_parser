"""Utility Functions for PyTiled"""

import json
import xml.etree.ElementTree as etree
from pathlib import Path
from typing import Any

from pytiled_parser.common_types import Color


def parse_color(color: str) -> Color:
    """Convert Tiled color format into PyTiled's.

    Tiled's color format is #AARRGGBB and PyTiled's is an RGBA tuple.

    Args:
        color (str): Tiled formatted color string.
    Returns:
        :Color: Color object in the format that PyTiled understands.
    """
    # the actual part we care about is always an even number
    if len(color) % 2:
        # strip initial '#' character
        color = color[1:]

    if len(color) == 6:
        # full opacity if no alpha specified
        return Color(int(color[0:2], 16), int(color[2:4], 16), int(color[4:6], 16), 255)
    elif len(color) == 8:
        return Color(
            int(color[2:4], 16),
            int(color[4:6], 16),
            int(color[6:8], 16),
            int(color[0:2], 16),
        )

    raise ValueError("Improperly formatted color passed to parse_color")


def check_format(file_path: Path, encoding: str) -> str:
    """Choose a parser from the file contents, regardless of the extension.

    Args:
        file_path: Path to a map, tileset, or object template.
        encoding: Character encoding used to read the file.

    Returns:
        "tmx" if the first line starts with "<" after stripping whitespace,
        otherwise "json". This selects a parser without validating the file.
    """
    with open(file_path, encoding=encoding) as file:
        line = file.readline().rstrip().strip()
        if line[0] == "<":
            return "tmx"
        else:
            return "json"


def load_object_template(file_path: Path, encoding: str) -> Any:
    """Load a Tiled object template and its optional external tileset.

    The tileset source is relative to the template file. For example, if
    ``templates/tree.tx`` references ``tiles/trees.tsj``, the tileset is read
    from ``templates/tiles/trees.tsj`` even when the map is in another directory.

    Args:
        file_path: Path to the object template.
        encoding: Character encoding used for both files.

    Returns:
        A tuple containing the raw template, the raw tileset, and the path
        to the tileset's parent directory. Each file is read independently
        as an XML root element or a JSON dictionary. If the template has
        no tileset, the last two items are both ``None``.
    """
    template_format = check_format(file_path, encoding)

    new_tileset = None
    new_tileset_path = None

    if template_format == "tmx":
        with open(file_path, encoding=encoding) as template_file:
            template = etree.parse(template_file).getroot()

            tileset_element = template.find("./tileset")
            if tileset_element is not None:
                tileset_path = Path(file_path.parent / tileset_element.attrib["source"])
                new_tileset = load_object_tileset(tileset_path, encoding)
                new_tileset_path = tileset_path.parent
    else:
        with open(file_path, encoding=encoding) as template_file:
            template = json.load(template_file)
            if "tileset" in template:
                tileset_path = Path(file_path.parent / template["tileset"]["source"])  # type: ignore
                new_tileset = load_object_tileset(tileset_path, encoding)
                new_tileset_path = tileset_path.parent

    return (template, new_tileset, new_tileset_path)


def load_object_tileset(file_path: Path, encoding: str) -> Any:
    """Read the raw tileset referenced by an object template.

    Args:
        file_path: Path to the tileset after resolving the template's source.
        encoding: Character encoding used to read the tileset.

    Returns:
        The XML root element or decoded JSON dictionary. The caller chooses
        the first global tile ID when adding the tileset to the map.
    """
    tileset_format = check_format(file_path, encoding)

    new_tileset = None

    with open(file_path, encoding=encoding) as tileset_file:
        if tileset_format == "tmx":
            new_tileset = etree.parse(tileset_file).getroot()
        else:
            new_tileset = json.load(tileset_file)

    return new_tileset
