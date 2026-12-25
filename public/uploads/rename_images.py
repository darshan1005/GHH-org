"""Rename all images in the uploads folder to image{number}.<ext> and update Content JSON references."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".avif"}
IMAGE_NAME_PATTERN = re.compile(r"^image(\d+)$")


def rename_images(uploads_dir: Path, content_dir: Path, dry_run: bool = False) -> dict[str, str]:
    """Rename non-standard image files in uploads_dir to image{number}.<ext>.

    Existing files matching image{number}.<ext> keep their numbers so existing
    references remain stable. Returns a mapping of old filename -> new filename.
    """
    used_numbers: set[int] = set()
    to_rename: list[Path] = []

    for path in sorted(uploads_dir.iterdir(), key=lambda p: p.name.lower()):
        if not path.is_file():
            continue
        if path.suffix.lower() not in IMAGE_EXTENSIONS:
            continue

        match = IMAGE_NAME_PATTERN.match(path.stem)
        if match and path.suffix == path.suffix.lower():
            used_numbers.add(int(match.group(1)))
        else:
            to_rename.append(path)

    next_num = max(used_numbers, default=0) + 1
    renames: dict[str, str] = {}

    for path in to_rename:
        while next_num in used_numbers:
            next_num += 1
        new_name = f"image{next_num}{path.suffix.lower()}"
        used_numbers.add(next_num)
        next_num += 1

        renames[path.name] = new_name
        if not dry_run:
            path.rename(uploads_dir / new_name)

    if renames and content_dir.is_dir():
        for json_file in sorted(content_dir.glob("*.json")):
            text = json_file.read_text(encoding="utf-8")
            updated = text
            for old_name, new_name in renames.items():
                updated = updated.replace(f"/uploads/{old_name}", f"/uploads/{new_name}")
            if updated != text:
                if not dry_run:
                    json_file.write_text(updated, encoding="utf-8")
                print(f"Updated references in {json_file.name}")

    return renames


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview renames without modifying files.",
    )
    args = parser.parse_args()

    uploads_dir = Path(__file__).resolve().parent
    content_dir = uploads_dir.parent.parent / "src" / "Content"

    renames = rename_images(uploads_dir, content_dir, dry_run=args.dry_run)
    if not renames:
        print("All images already follow the image{number} naming convention.")
        return

    action = "Would rename" if args.dry_run else "Renamed"
    for old_name, new_name in renames.items():
        print(f"{action}: {old_name} -> {new_name}")
    print(f"Total: {len(renames)} image(s).")


if __name__ == "__main__":
    main()
