"""Tests for the generated Pydantic classes

Run from the repository root with: python -m unittest discover -s mxlims/test
"""

import importlib
import json
import pkgutil
import unittest
from pathlib import Path

from pydantic import ValidationError

import mxlims
from mxlims import mxpydantic
from mxlims.impl.MxlimsImplementation import MxlimsImplementation

JSON_DIR = Path(mxlims.__file__).resolve().parent / "test" / "json"
DATATYPES = ("PointCloud", "Rectangle", "ReflectionStatistics", "ResolutionCutoffs")


def clear_objects() -> None:
    """Remove all MXLIMS objects from memory, as test files share uuids"""
    for objects in MxlimsImplementation._objects_by_id.values():
        objects.clear()


class TestPydantic(unittest.TestCase):
    def setUp(self):
        clear_objects()
        self.addCleanup(clear_objects)

    def test_modules_import(self):
        # onerror: subpackages that fail to import are reported by import_module
        names = [
            info.name
            for info in pkgutil.walk_packages(
                mxpydantic.__path__, mxpydantic.__name__ + ".", onerror=lambda name: None
            )
        ]
        self.assertIn("mxlims.mxpydantic.core.BaseDataset", names)
        for name in names:
            with self.subTest(name):
                importlib.import_module(name)

    def test_datatypes_match_schemas(self):
        """Pydantic must accept and reject the same files as the JSON schemas"""
        for name in DATATYPES:
            module = importlib.import_module(f"mxlims.mxpydantic.datatypes.{name}")
            cls = getattr(module, name)
            for validity in ("valid", "invalid"):
                fpaths = sorted(
                    (JSON_DIR / "all" / "datatypes" / name / validity).glob("*.json")
                )
                self.assertTrue(fpaths, f"No {validity} test files for {name}")
                for fpath in fpaths:
                    data = json.loads(fpath.read_text(encoding="utf-8"))
                    with self.subTest(name, validity=validity, file=fpath.name):
                        if validity == "valid":
                            cls.model_validate(data)
                        else:
                            with self.assertRaises(ValidationError):
                                cls.model_validate(data)

    def test_load_valid_messages(self):
        topdir = JSON_DIR / f"v{mxlims.__version__}" / "messages"
        fpaths = sorted(topdir.glob("*/valid/*.json"))
        self.assertTrue(fpaths, f"No valid messages in {topdir}")
        for fpath in fpaths:
            name = fpath.parts[-3]
            module = importlib.import_module(f"mxlims.mxpydantic.messages.{name}")
            clear_objects()
            with self.subTest(name, file=fpath.name):
                getattr(module, name).from_message_file(fpath)


if __name__ == "__main__":
    unittest.main()
