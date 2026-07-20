#!/usr/bin/env python3
"""Validate the distributable Chtholly Codex v2 pet package."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from PIL import Image


COLUMNS = 8
ROWS = 11
CELL_WIDTH = 192
CELL_HEIGHT = 208
EXPECTED_FRAMES = {
    0: 6,
    1: 8,
    2: 8,
    3: 4,
    4: 5,
    5: 8,
    6: 6,
    7: 6,
    8: 6,
    9: 8,
    10: 8,
}
NEUTRAL_LOOK_FRAME = (0, 6)


def nontransparent_pixels(image: Image.Image) -> int:
    return sum(image.getchannel("A").histogram()[1:])


def transparent_rgb_residue(image: Image.Image) -> int:
    data = image.convert("RGBA").tobytes()
    return sum(
        1
        for index in range(0, len(data), 4)
        if data[index + 3] == 0 and any(data[index : index + 3])
    )


def validate(root: Path) -> dict[str, object]:
    errors: list[str] = []
    manifest_path = root / "pet.json"

    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return {"ok": False, "errors": [f"invalid pet.json: {exc}"]}

    if manifest.get("id") != "chtholly":
        errors.append("pet.json id must be chtholly")
    if manifest.get("spriteVersionNumber") != 2:
        errors.append("spriteVersionNumber must be 2")
    if manifest.get("spritesheetPath") != "spritesheet.webp":
        errors.append("spritesheetPath must be spritesheet.webp")

    atlas_path = root / str(manifest.get("spritesheetPath", "spritesheet.webp"))
    try:
        atlas = Image.open(atlas_path).convert("RGBA")
    except OSError as exc:
        return {"ok": False, "errors": [*errors, f"invalid spritesheet: {exc}"]}

    expected_size = (COLUMNS * CELL_WIDTH, ROWS * CELL_HEIGHT)
    if atlas.size != expected_size:
        errors.append(f"spritesheet size must be {expected_size}, got {atlas.size}")

    if atlas.size == expected_size:
        for row, frame_count in EXPECTED_FRAMES.items():
            for column in range(COLUMNS):
                cell = atlas.crop(
                    (
                        column * CELL_WIDTH,
                        row * CELL_HEIGHT,
                        (column + 1) * CELL_WIDTH,
                        (row + 1) * CELL_HEIGHT,
                    )
                )
                count = nontransparent_pixels(cell)
                used = column < frame_count or (row, column) == NEUTRAL_LOOK_FRAME
                if used and count < 500:
                    errors.append(f"used cell {row}:{column} is empty or too small")
                if not used and count != 0:
                    errors.append(f"unused cell {row}:{column} is not transparent")

    residue = transparent_rgb_residue(atlas)
    if residue:
        errors.append(f"transparent pixels contain RGB residue: {residue}")

    return {
        "ok": not errors,
        "file": "spritesheet.webp",
        "format": "WEBP",
        "mode": "RGBA",
        "columns": COLUMNS,
        "rows": ROWS,
        "width": atlas.width,
        "height": atlas.height,
        "transparent_rgb_residue_pixels": residue,
        "errors": errors,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--json-out")
    args = parser.parse_args()

    result = validate(Path(args.root).resolve())
    output = json.dumps(result, ensure_ascii=False, indent=2)
    print(output)

    if args.json_out:
        Path(args.json_out).write_text(output + "\n", encoding="utf-8")

    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
