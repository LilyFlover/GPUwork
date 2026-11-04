"""CPU-only checks for dataset conversion, strict evaluation and package filters."""
import array
import gzip
import importlib.util
import pathlib
import struct
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import prepare_mnist as prep
import evaluate
import pack

class ToolTests(unittest.TestCase):
    def test_stdout_contract(self):
        self.assertEqual(evaluate.parse_predictions(b"0\n9\n2\n", 3), [0, 9, 2])
        for raw in (b"0 1", b"0 1 2 3", b"0 debug 2", b"0 10 2", b"0 1.0 2", b"0 -1 2"):
            with self.assertRaises(ValueError):
                evaluate.parse_predictions(raw, 3)

    def test_label_format(self):
        with tempfile.TemporaryDirectory() as t:
            path = pathlib.Path(t) / "labels"
            path.write_bytes(struct.pack("<3i", 0, 9, 4))
            self.assertEqual(evaluate.read_labels(path, 3), [0, 9, 4])
            with self.assertRaises(ValueError):
                evaluate.read_labels(path, 2)
            path.write_bytes(struct.pack("<i", -1))
            with self.assertRaises(ValueError):
                evaluate.read_labels(path, 1)

    def test_bad_offline_hash(self):
        with tempfile.TemporaryDirectory() as t:
            path = pathlib.Path(t)
            (path / next(iter(prep.FILES))).write_bytes(b"not official MNIST")
            with self.assertRaisesRegex(ValueError, "MD5"):
                prep.verified_files(path, True)

    def test_idx_conversion_real_format_synthetic_fixture(self):
        # These are clearly synthetic CPU fixtures, never accuracy evidence.
        with tempfile.TemporaryDirectory() as t:
            raw, out = pathlib.Path(t) / "raw", pathlib.Path(t) / "out"
            raw.mkdir()
            for prefix, n in (("train", 60000), ("t10k", 10000)):
                with gzip.open(raw / f"{prefix}-images-idx3-ubyte.gz", "wb") as f:
                    f.write(struct.pack(">4I", 2051, n, 28, 28))
                    # first pixels exercise normalization and float32 conversion
                    f.write(bytes([0, 127, 255]) + bytes(n * 784 - 3))
                with gzip.open(raw / f"{prefix}-labels-idx1-ubyte.gz", "wb") as f:
                    f.write(struct.pack(">2I", 2049, n) + bytes(i % 10 for i in range(n)))
            m = prep.convert(raw, out)
            for split, n in (("train", 60000), ("test", 10000)):
                img = out / f"{split}_images.f32"
                self.assertEqual(img.stat().st_size, n * 784 * 4)
                with img.open("rb") as f:
                    values = struct.unpack("<3f", f.read(12))
                self.assertEqual(values[0], 0)
                self.assertAlmostEqual(values[1], 127 / 255, places=7)
                self.assertEqual(values[2], 1)
                label = out / f"{split}_labels.i32"
                self.assertEqual(label.stat().st_size, n * 4)
                with label.open("rb") as f:
                    self.assertEqual(struct.unpack("<10i", f.read(40)), tuple(range(10)))
                self.assertEqual(prep.digest(img), m["splits"][split]["images_sha256"])

    def test_package_rules_and_missing_evidence(self):
        files = pack.collect(ROOT, True)
        names = [p.relative_to(ROOT).as_posix() for p in files]
        self.assertIn("main.cu", names)
        self.assertIn("scripts/prepare_mnist.py", names)
        self.assertFalse(any(n.startswith(("data/", "build/", "work/")) for n in names))
        with tempfile.TemporaryDirectory() as t:
            with self.assertRaises((ValueError, FileNotFoundError)):
                pack.check_evidence(pathlib.Path(t))

    def test_symlink_rejected(self):
        with tempfile.TemporaryDirectory() as t:
            root = pathlib.Path(t)
            for name in pack.FILES:
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_text("fixture", encoding="utf-8")
            (root / "scripts").mkdir(); (root / "tests").mkdir()
            try:
                (root / "scripts/bad.py").symlink_to(root / "main.cu")
            except OSError:
                self.skipTest("symlink unavailable on this platform")
            with self.assertRaisesRegex(ValueError, "symlink"):
                pack.collect(root, True)

if __name__ == "__main__":
    unittest.main()
