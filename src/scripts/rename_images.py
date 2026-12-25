"""Rename all images in public/uploads to image{number}.<ext> and sync src/Content/Gallery.json."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".avif"}
IMAGE_NAME_PATTERN = re.compile(r"^image(\d+)$")


def _natural_sort_key(path: Path) -> tuple[int, str]:
    match = IMAGE_NAME_PATTERN.match(path.stem)
    if match:
        return (int(match.group(1)), path.name.lower())
    return (0, path.name.lower())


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


def sync_gallery_json(uploads_dir: Path, content_dir: Path, dry_run: bool = False) -> int:
    """Ensure Gallery.json includes every gallery image in uploads_dir without duplicates."""
    gallery_file = content_dir / "Gallery.json"
    if not gallery_file.is_file():
        return 0

    banner_srcs: set[str] = set()
    banner_file = content_dir / "Banner.json"
    if banner_file.is_file():
        banner_data = json.loads(banner_file.read_text(encoding="utf-8"))
        for banner in banner_data.get("banners", []):
            if banner.get("image"):
                banner_srcs.add(banner["image"])

    gallery_data = json.loads(gallery_file.read_text(encoding="utf-8"))
    existing_images = gallery_data.get("images", [])

    disk_files = [
        p
        for p in uploads_dir.iterdir()
        if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS
    ]
    disk_files.sort(key=_natural_sort_key)
    valid_srcs = {f"/uploads/{p.name}" for p in disk_files}

    seen_srcs: set[str] = set()
    synced_images: list[dict] = []

    for item in existing_images:
        src = item.get("src", "")
        if not src or src in seen_srcs or src not in valid_srcs or src in banner_srcs:
            continue
        seen_srcs.add(src)
        synced_images.append(item)

    added_count = 0
    for path in disk_files:
        src = f"/uploads/{path.name}"
        if src in seen_srcs or src in banner_srcs:
            continue
        seen_srcs.add(src)
        synced_images.append(
            {
                "alt": "Gallery Image",
                "caption": "",
                "src": src,
            }
        )
        added_count += 1

    if synced_images != existing_images:
        if not dry_run:
            gallery_data["images"] = synced_images
            gallery_file.write_text(
                json.dumps(gallery_data, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
        print(f"Synced Gallery.json ({len(synced_images)} total, {added_count} added)")

    return added_count


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview changes without modifying files.",
    )
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parent.parent.parent
    uploads_dir = project_root / "public" / "uploads"
    content_dir = project_root / "src" / "Content"

    renames = rename_images(uploads_dir, content_dir, dry_run=args.dry_run)
    if not renames:
        print("All images already follow the image{number} naming convention.")
    else:
        action = "Would rename" if args.dry_run else "Renamed"
        for old_name, new_name in renames.items():
            print(f"{action}: {old_name} -> {new_name}")
        print(f"Total renamed: {len(renames)} image(s).")

    sync_gallery_json(uploads_dir, content_dir, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
