"""Round trips and damaged files, run against the compiled program.

Run:  make -C backend && python3 -m unittest discover -s tests -v
"""
import random
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HUFF = ROOT / "backend" / "huff"


class HuffmanTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)

    def huff(self, mode, data):
        src, dst = self.dir / "in", self.dir / "out"
        src.write_bytes(data)
        dst.unlink(missing_ok=True)
        result = subprocess.run([HUFF, mode, src, dst], capture_output=True, text=True, timeout=30)
        return result, dst.read_bytes() if dst.exists() else None

    def round_trip(self, data):
        result, packed = self.huff("compress", data)
        self.assertEqual(result.returncode, 0, result.stdout)
        result, restored = self.huff("decompress", packed)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(restored, data)
        return packed

    def test_samples(self):
        for path in sorted((ROOT / "samples").glob("*.txt")):
            with self.subTest(path.name):
                self.round_trip(path.read_bytes())

    def test_every_byte_value(self):
        self.round_trip(bytes(range(256)) * 3)

    def test_random_bytes(self):
        self.round_trip(random.Random(1).randbytes(20_000))

    def test_very_uneven_frequencies_give_long_codes(self):
        a, b, data = 1, 1, b""
        for symbol in range(20):
            data += bytes([symbol]) * a
            a, b = b, a + b
        self.round_trip(data)

    def test_repetitive_text_gets_smaller(self):
        data = b"abracadabra " * 500
        self.assertLess(len(self.round_trip(data)), len(data) // 2)

    def test_damaged_files_give_an_error(self):
        _, packed = self.huff("compress", b"hello huffman, hello trees")
        bad = {
            "not a .huf file": b"just some text",
            "empty": b"",
            "header cut short": packed[:12],
            "data cut short": packed[:-3],
            "impossible symbol count": b"HUF" + struct.pack("i", 2_000_000_000) + packed[7:],
            "bytes but no symbols": b"HUF" + struct.pack("ii", 0, 5) + b"\xff",
        }
        for name, data in bad.items():
            with self.subTest(name):
                result, _ = self.huff("decompress", data)
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn("Error", result.stdout)


if __name__ == "__main__":
    unittest.main()
