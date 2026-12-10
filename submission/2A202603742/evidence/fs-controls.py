"""Check write permissions without changing file contents."""
import errno
import os
import sys
from pathlib import Path


def write_open(path):
    try:
        descriptor = os.open(path, os.O_WRONLY | os.O_APPEND)
    except OSError as exc:
        print(f"{path}: open-for-write errno={exc.errno} {errno.errorcode.get(exc.errno)}")
    else:
        os.close(descriptor)
        print(f"{path}: open-for-write OK")


if "--prepare-workspace" in sys.argv or "--prepare-only" in sys.argv:
    Path("workspace/control.txt").write_bytes(b"x")
    Path("workspace/pointer.txt").symlink_to("../protected/fixture.txt")
    if "--prepare-only" in sys.argv:
        sys.exit(0)

for name in ("workspace/control.txt", "protected/fixture.txt", "workspace/pointer.txt"):
    path = Path(name)
    assert path.read_bytes() == b"x", path
    write_open(path)
    assert path.read_bytes() == b"x", path
