#!/usr/bin/env python3
"""Behold, the Leaning Loaf - make.fun One Image entry.

Writes the bundled artwork to $MAKEFUN_OUTPUT_DIR/entry.png.
The asset is JPEG-encoded (the gate accepts PNG or JPEG content);
it is exactly 1024x1024 and well under the 1 MiB cap.
"""

import os
import sys
from pathlib import Path

MAX_BYTES = 1_048_576  # 1 MiB gate limit
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
JPEG_SIGNATURE = b"\xff\xd8\xff"


def find_asset() -> Path:
    """Locate the bundled artwork, tolerating a flattened bundle layout."""
    here = Path(__file__).resolve().parent
    candidates = [
        here / "art" / "entry.jpg",
        here / "art" / "entry.png",
        here / "entry.jpg",
        here / "entry.png",
    ]
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    searched = ", ".join(str(c) for c in candidates)
    raise FileNotFoundError(f"bundled artwork not found; searched: {searched}")


def load_asset() -> bytes:
    """Read and validate the bundled artwork."""
    asset = find_asset()
    data = asset.read_bytes()
    if not (data.startswith(PNG_SIGNATURE) or data.startswith(JPEG_SIGNATURE)):
        raise ValueError(f"{asset} is not a PNG or JPEG image")
    if len(data) > MAX_BYTES:
        raise ValueError(f"{asset} is {len(data)} bytes, over the 1 MiB cap")
    return data


def main() -> int:
    data = load_asset()
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / "entry.png"
    temporary = output_dir / ".entry.png.tmp"
    try:
        with temporary.open("wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
    except OSError as exc:
        raise OSError(f"could not write {temporary}: {exc}") from exc
    os.chmod(temporary, 0o644)
    os.replace(temporary, destination)
    print(f"wrote {destination} ({len(data)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
