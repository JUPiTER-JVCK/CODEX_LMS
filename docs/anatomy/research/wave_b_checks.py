"""File-based readers for generated Wave B fixtures."""

from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory


@contextmanager
def sample_file(sample):
    with TemporaryDirectory(dir=Path(__file__).parent) as folder:
        path = Path(folder) / sample.filename
        path.write_bytes(sample.data)
        yield path
