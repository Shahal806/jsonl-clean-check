import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


def run_cli(*args):
    script = Path(__file__).with_name('check.py')
    return subprocess.run([sys.executable, script, *args], capture_output=True, text=True)


class CommandTests(unittest.TestCase):
    def test_check_report(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        data = root / 'rows.jsonl'
        valid = b'{"id":1}\n{"id":"1"}\n'
        data.write_bytes(valid)
        self.assertEqual(run_cli(data, '--unique', 'id').returncode, 0)
        deep = b'[' * 20000 + b']' * 20000
        data.write_bytes(deep + b'\n' + valid + b'{"id":1}\n')
        result = run_cli(data, '--unique', 'id')
        self.assertEqual(result.returncode, 1)
        self.assertIn('rows.jsonl:1: JSON nesting too deep', result.stderr)
        self.assertIn('rows.jsonl:4: duplicate id (first seen at line 2)', result.stderr)
        self.assertIn('3 object row(s), 2 error(s)', result.stdout)
