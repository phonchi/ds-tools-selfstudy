"""If one of these fails, your data is not the course snapshot."""
import hashlib
import json

from src.bridge import RAW, load_hourly, load_weather


def test_files_are_untouched():
    expected = json.loads((RAW / "SNAPSHOT.json").read_text())["files"]
    for name, digest in expected.items():
        assert hashlib.sha256((RAW / name).read_bytes()).hexdigest() == digest, name


def test_shapes():
    assert load_hourly().shape == (124128, 4)
    assert load_weather().shape == (5172, 5)
