"""Offline regression checks for the retained Python driver's CLI."""
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch


SOURCE = Path(__file__).resolve().parents[1] / "apple_remote_mic.py"
SPEC = importlib.util.spec_from_file_location("apple_remote_mic", SOURCE)
remote = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(remote)


class LegacyCliTests(unittest.TestCase):
    def test_live_capture_requires_explicit_address(self):
        for arguments in ([], ["--monitor"], ["--direct-monitor"]):
            with self.subTest(arguments=arguments):
                with patch("sys.argv", [str(SOURCE), *arguments]):
                    with patch("sys.stderr"):
                        with self.assertRaises(SystemExit) as error:
                            remote.main()
                self.assertEqual(error.exception.code, 2)

    def test_offline_inspection_needs_no_address(self):
        with patch("sys.argv", [str(SOURCE), "--inspect-capture", "trace.btsnoop"]):
            with patch.object(remote, "inspect") as inspect:
                remote.main()
        inspect.assert_called_once_with("trace.btsnoop")

    def test_monitor_uses_the_explicit_address(self):
        with patch("sys.argv", [str(SOURCE), "--monitor", "--mac", "AA:BB:CC:DD:EE:FF"]):
            with patch.object(remote, "monitor") as monitor:
                remote.main()
        monitor.assert_called_once_with("AA:BB:CC:DD:EE:FF")


if __name__ == "__main__":
    unittest.main()
