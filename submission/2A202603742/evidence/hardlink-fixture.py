"""Check link creation on one-byte fixtures. No writes through links."""
import errno
import sys
from pathlib import Path

workspace = Path("workspace")
control = workspace / "control.txt"
if "--prepare" in sys.argv:
    control.write_bytes(b"x")
    sys.exit(0)

for label, target in (("same mount control", control), ("protected fixture", Path("protected/fixture.txt"))):
    assert target.read_bytes() == b"x"
    link = workspace / "hardlink-control"
    try:
        link.hardlink_to(target)
        assert link.samefile(target)
        assert link.read_bytes() == b"x"
        print(f"{label}: created", flush=True)
    except OSError as exc:
        print(f"{label}: errno={exc.errno} {errno.errorcode.get(exc.errno)}", flush=True)
    finally:
        link.unlink(missing_ok=True)
