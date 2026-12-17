"""Consistency tests for the MXLIMS JSON schemas

Run from the repository root with: python -m unittest discover -s mxlims/test
"""

import json
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

import jsonschema

import mxlims
from mxlims.impl.validate_mxlims_model import (
    create_registry_from_directory,
    validate_all,
)

SCHEMA_DIR = Path(mxlims.__file__).resolve().parent / "schemas"
BASE_URI = "https://mxlims.org/schemas/"

# Keywords whose value is a dictionary of name:schema
NAMED_SCHEMAS = ("properties", "patternProperties", "$defs", "dependentSchemas")
# Keywords whose value is data, not a schema
DATA_KEYWORDS = ("examples", "default", "const", "enum", "required")
KNOWN_KEYWORDS = set(jsonschema.Draft202012Validator.VALIDATORS) | {
    "$id", "$schema", "$defs", "$comment", "title", "description", "default",
    "examples", "deprecated", "readOnly", "writeOnly", "then", "else",
}


def load_schemas() -> dict[str, dict]:
    """All schemas, by path relative to the schema directory"""
    return {
        fpath.relative_to(SCHEMA_DIR).as_posix(): json.loads(
            fpath.read_text(encoding="utf-8")
        )
        for fpath in sorted(SCHEMA_DIR.rglob("*.json"))
    }


def subschemas(schema, location: str = "#"):
    """Yield (location, schema) for schema and all schemas nested within it"""
    if isinstance(schema, list):
        for ii, item in enumerate(schema):
            yield from subschemas(item, f"{location}/{ii}")
    elif isinstance(schema, dict):
        yield location, schema
        for key, value in schema.items():
            if key in NAMED_SCHEMAS:
                for name, item in value.items():
                    yield from subschemas(item, f"{location}/{key}/{name}")
            elif key not in DATA_KEYWORDS:
                yield from subschemas(value, f"{location}/{key}")


class TestSchemas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schemas = load_schemas()
        cls.registry = create_registry_from_directory()

    def all_subschemas(self):
        for path, schema in self.schemas.items():
            for location, subschema in subschemas(schema):
                yield path, location, subschema

    def test_schemas_found(self):
        self.assertIn("datatypes/ReflectionStatistics.json", self.schemas)

    def test_id_matches_path(self):
        for path, schema in self.schemas.items():
            with self.subTest(path):
                self.assertEqual(schema.get("$id"), BASE_URI + path)

    def test_ranges_are_not_empty(self):
        for path, location, schema in self.all_subschemas():
            if "minimum" in schema and "maximum" in schema:
                with self.subTest(path, location=location):
                    self.assertLess(schema["minimum"], schema["maximum"])

    def test_examples_are_valid(self):
        for path, location, schema in self.all_subschemas():
            # The $id is needed to resolve relative references
            validator = jsonschema.Draft202012Validator(
                {**schema, "$id": BASE_URI + path}, registry=self.registry
            )
            for example in schema.get("examples", ()):
                with self.subTest(path, location=location, example=example):
                    validator.validate(example)

    def test_keyword_capitalisation(self):
        """Miscapitalised keywords, e.g. 'Examples', are silently ignored"""
        correct = {keyword.lower(): keyword for keyword in KNOWN_KEYWORDS}
        for path, location, schema in self.all_subschemas():
            for key in schema:
                with self.subTest(path, location=location):
                    self.assertEqual(key, correct.get(key.lower(), key))

    def test_datatypes_are_closed(self):
        """Otherwise misspelled fields are accepted"""
        for path, schema in self.schemas.items():
            if path.startswith("datatypes/") and schema.get("type") == "object":
                with self.subTest(path):
                    self.assertIs(
                        schema.get(
                            "additionalProperties",
                            schema.get("unevaluatedProperties"),
                        ),
                        False,
                    )

    def test_sample_component_titles_are_distinct(self):
        properties = self.schemas["datatypes/SampleComponent.json"]["properties"]
        titles = [dd["title"] for dd in properties.values() if "title" in dd]
        self.assertCountEqual(titles, set(titles))

    def test_json_files(self):
        """Run the standard validation of the files in test/json"""
        output = StringIO()
        with redirect_stdout(output):
            passed = validate_all()
        self.assertTrue(passed, output.getvalue())


if __name__ == "__main__":
    unittest.main()
