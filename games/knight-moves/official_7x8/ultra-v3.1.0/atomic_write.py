"""Atomic replacement of a single regular-file output, preserving old contents on failure."""
import os
import stat
import tempfile
from pathlib import Path


def atomic_text(path, text):
    path = Path(path).absolute()
    mode = None
    try:
        previous = path.lstat()
        if not stat.S_ISREG(previous.st_mode):
            raise ValueError(f'Output must be a regular file: {path}')
        mode = stat.S_IMODE(previous.st_mode)
    except FileNotFoundError:
        pass
    # Same directory ensures rename does not cross filesystems. A failure
    # before replacement leaves the previous artifact intact.
    fd, tmp = tempfile.mkstemp(prefix='.km-write-', dir=path.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            if mode is not None:
                os.chmod(tmp, mode)
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        Path(tmp).unlink(missing_ok=True)
