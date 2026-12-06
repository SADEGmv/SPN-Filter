import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from SPN_Filter import load_numbers, record_number


SCRIPT = Path(__file__).resolve().parents[1] / "SPN_Filter.py"


class SPNFilterTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.workdir = Path(directory.name)
        self.output = self.workdir / "phone_numbers.txt"

    def run_script(self, input_text):
        return subprocess.run(
            [sys.executable, str(SCRIPT)],
            cwd=self.workdir, input=input_text, text=True, capture_output=True, timeout=20,
        )

    def test_duplicates_are_counted_across_runs(self):
        first = self.run_script("(202) 555-0101\n202-555-0101\nexit\n")
        second = self.run_script("202 555 0101\n202-555-0102\nexit\n")

        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertIn("entered 3 times", second.stdout)
        self.assertEqual(
            self.output.read_text(encoding="utf-8"),
            "1. 202-555-0101 (entry count: 3)\n2. 202-555-0102 (entry count: 1)\n",
        )

    def test_exit_and_eof_do_not_create_output(self):
        for value in ("  EXiT  \n", ""):
            with self.subTest(value=value):
                result = self.run_script(value)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertFalse(self.output.exists())

    def test_exit_without_valid_input_preserves_file(self):
        original = b"1. 202-555-0101 (entry count: 3)\r\n"
        self.output.write_bytes(original)
        original_timestamp = self.output.stat().st_mtime_ns
        result = self.run_script("call2025550101\n+1 202 555 0101\nexit\n")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.count("Enter a 10-digit phone number"), 2)
        self.assertEqual(self.output.read_bytes(), original)
        self.assertEqual(self.output.stat().st_mtime_ns, original_timestamp)

    def test_legacy_digit_variants_are_counted_together(self):
        self.output.write_text(
            "2. 202-555-0101 (entry count: 2)\n"
            "7. ۲۰۲-۵۵۵-۰۱۰۱ (entry count: 1)\n"
            "9. 202-555-0103 (entry count: 2)\n",
            encoding="utf-8",
        )

        result = self.run_script("2025550101\n2025550102\nexit\n")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            self.output.read_text(encoding="utf-8"),
            "2. 202-555-0101 (entry count: 4)\n"
            "9. 202-555-0103 (entry count: 2)\n"
            "10. 202-555-0102 (entry count: 1)\n",
        )

    def test_unicode_input_matches_saved_ascii_number(self):
        self.output.write_text("1. 202-555-0101 (entry count: 2)\n", encoding="utf-8")
        result = subprocess.run(
            [sys.executable, "-X", "utf8", str(SCRIPT)],
            cwd=self.workdir, input="۲۰۲-۵۵۵-۰۱۰۱\nexit\n", encoding="utf-8",
            capture_output=True, timeout=20,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("entered 3 times", result.stdout)
        self.assertEqual(self.output.read_text(encoding="utf-8"), "1. 202-555-0101 (entry count: 3)\n")

    def test_invalid_saved_data_is_preserved(self):
        original = b"not a saved entry\r\n"
        self.output.write_bytes(original)
        result = self.run_script("2025550101\n")

        self.assertEqual(result.returncode, 1)
        self.assertIn("line 1", result.stderr)
        self.assertEqual(self.output.read_bytes(), original)

    def test_failed_replace_preserves_file(self):
        original = b"1. 202-555-0101 (entry count: 1)\r\n"
        self.output.write_bytes(original)
        with patch.object(Path, "replace", side_effect=PermissionError("test failure")):
            with self.assertRaises(PermissionError):
                record_number(self.output, "202-555-0101")

        self.assertEqual(self.output.read_bytes(), original)
        self.assertEqual(list(self.workdir.glob("*.tmp")), [])

    def test_simultaneous_runs_keep_every_entry(self):
        processes = []
        try:
            for _ in range(4):
                process = subprocess.Popen(
                    [sys.executable, str(SCRIPT)],
                    cwd=self.workdir, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE, text=True,
                )
                processes.append(process)
            for process in processes:
                process.stdin.write("2025550101\nexit\n")
                process.stdin.flush()
            for process in processes:
                _, error = process.communicate(timeout=20)
                self.assertEqual(process.returncode, 0, error)
        finally:
            for process in processes:
                if process.poll() is None:
                    process.kill()
                    process.communicate()

        numbers, _ = load_numbers(self.output)
        self.assertEqual(numbers["202-555-0101"], {"id": 1, "count": 4})
