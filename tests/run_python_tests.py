"""Runs the Remote Script unit tests without Live (the Live-only surface.py is never imported)."""

import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "RemoteScript"), str(ROOT / "tests" / "python")]

suite = unittest.defaultTestLoader.discover(str(ROOT / "tests" / "python"))
result = unittest.TextTestRunner(verbosity=1).run(suite)
sys.exit(0 if result.wasSuccessful() else 1)
