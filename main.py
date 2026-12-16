"""Publish the printer's defence, checking the gate before writing.

The competition gate accepts UTF-8 text of 1 to 200 characters that is
not only white space, as one line. This entrypoint validates the
committed entry.txt against that gate, then byte-copies it into
$MAKEFUN_OUTPUT_DIR (default /output) atomically, so the grader never
sees a half-written file.
"""

import os
import tempfile
from pathlib import Path

MAX_CHARS = 200


def load_entry(path: Path) -> bytes:
    raw = path.read_bytes()
    text = raw.decode("utf-8")  # raises if the entry is not UTF-8
    line = text.strip()
    if not line:
        raise ValueError("entry.txt is blank")
    if "\n" in line or "\r" in line:
        raise ValueError("entry.txt must be a single line")
    if len(text) > MAX_CHARS:
        raise ValueError(f"entry.txt is {len(text)} characters, over {MAX_CHARS}")
    return raw


def publish(raw: bytes, out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(raw)
        target = out_dir / "entry.txt"
        os.replace(tmp_name, target)
        return target
    except BaseException:
        Path(tmp_name).unlink(missing_ok=True)
        raise


def main() -> None:
    here = Path(__file__).resolve().parent
    raw = load_entry(here / "entry.txt")
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    publish(raw, out_dir)


if __name__ == "__main__":
    main()
