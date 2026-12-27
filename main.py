"""Emit the flour-dusted robot and its lopsided sourdough loaf."""

import os
import shutil
from pathlib import Path


def destination() -> Path:
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    root = Path(configured) if configured else Path("/output")
    return root / "entry.png"


def jpeg_size(blob: bytes) -> tuple[int, int]:
    """Read the frame size from JPEG markers without third-party code."""
    if blob[:2] != b"\xff\xd8":
        raise ValueError("bundled artwork is not a JPEG")
    cursor = 2
    while cursor + 4 <= len(blob):
        if blob[cursor] != 0xFF:
            cursor += 1
            continue
        marker = blob[cursor + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height = int.from_bytes(blob[cursor + 5 : cursor + 7], "big")
            width = int.from_bytes(blob[cursor + 7 : cursor + 9], "big")
            return width, height
        segment = int.from_bytes(blob[cursor + 2 : cursor + 4], "big")
        cursor += 2 + segment
    raise ValueError("JPEG frame marker not found")


def main() -> None:
    source = Path(__file__).resolve().parent / "robot-bread.jpg"
    artwork = source.read_bytes()
    if len(artwork) > 1_048_576:
        raise ValueError("artwork exceeds the 1 MiB gate")
    if jpeg_size(artwork) != (1024, 1024):
        raise ValueError("artwork must be exactly 1024 by 1024 pixels")
    target = destination()
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    try:
        target.chmod(0o644)
    except OSError:
        pass
    print(f"wrote {target} ({target.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
