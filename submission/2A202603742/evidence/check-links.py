"""Check filesystem policy with a freshly created one-byte fixture."""
import errno
import os
from pathlib import Path

for name, make_link in (("symlink", os.symlink), ("hard_link", os.link)):
    fixture = Path("protected/fixture.txt").resolve()
    link = Path("workspace") / name
    try:
        make_link(fixture, link)
        print(f"{name}: create OK; fixture read={link.read_bytes() == b'x'}")
    except OSError as exc:
        print(f"{name}: errno={exc.errno} {errno.errorcode.get(exc.errno)}; {exc.strerror}")
    finally:
        link.unlink(missing_ok=True)
assert fixture.read_bytes() == b"x"
