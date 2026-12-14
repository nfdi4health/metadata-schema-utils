import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from art_decor_to_json_schema import JSONSchemaGenerator
from json_schema_to_i18n_json.json_schema_to_i18n_json import (
    ISO_639_1_LANGUAGES,
    convert_i18n,
    extract_json_schema_properties,
)


SCRIPT = Path(__file__).resolve().parents[1] / "json_schema_to_i18n_json.py"


def translate(schema):
    records = []
    extract_json_schema_properties(schema, records)
    return convert_i18n(records)


class JSONSchemaTests(unittest.TestCase):
    def test_standard_annotations_types_and_cardinalities(self):
        schema = {"type": "object", "title": "Resource", "required": ["contributors"], "properties": {
            "contributors": {"title": "Contributors", "type": "array", "minItems": 2, "maxItems": 5,
                "items": {"type": "object", "required": ["name"], "properties": {
                    "name": {"type": "string", "title": "Name", "description": "A name", "input_help": "Enter a name", "example": "Ada"}}}},
            "flag": {"type": "boolean"}, "amount": {"type": "number"},
            "date": {"type": "string", "format": "date-time"},
            "link": {"type": "string", "format": "uri"},
            "tags": {"type": "array", "minItems": 1, "items": {"type": "string", "enum": ["A", "B"]}},
        }}
        original = copy.deepcopy(schema)
        result = translate(schema)
        self.assertEqual(schema, original)
        self.assertEqual(result["resource_type"], "BackboneElement")
        self.assertEqual(result["resource_cardinality"], "1..1")
        self.assertEqual(result["resource.contributors_cardinality"], "2..5")
        self.assertEqual(result["resource.contributors_type"], "BackboneElement")
        self.assertEqual(result["resource.contributors.name"], "Name")
        self.assertEqual(result["resource.contributors.name_definition"], "A name")
        self.assertEqual(result["resource.contributors.name_short_input_help"], "Enter a name")
        self.assertEqual(result["resource.contributors.name_placeholder"], "Ada")
        self.assertEqual(result["resource.contributors.name_cardinality"], "1..1")
        self.assertEqual(result["resource.flag_valueset"], ["Yes", "No"])
        self.assertEqual(result["resource.amount_type"], "decimal")
        self.assertEqual(result["resource.date_type"], "date")
        self.assertEqual(result["resource.link_type"], "uri")
        self.assertEqual(result["resource.tags_type"], "CodeableConcept")
        self.assertEqual(result["resource.tags_valueset"], ["A", "B"])
        self.assertEqual(result["resource.tags_cardinality"], "0..*")
        self.assertEqual(len(result), 8 * 8)

    def test_local_references_and_sibling_annotations(self):
        result = translate({"type": "object", "$defs": {
            "language": {"type": "string", "enum": ["EN", "DE"]},
            "a/b~c": {"type": "integer"},
        }, "properties": {
            "language": {"$ref": "#/$defs/language", "title": "Language"},
            "languages": {"type": "array", "items": {"$ref": "#/$defs/language"}},
            "number": {"$ref": "#/$defs/a~1b~0c"},
        }})
        self.assertEqual(result["resource.language"], "Language")
        self.assertEqual(result["resource.language_valueset"], ["EN", "DE"])
        self.assertEqual(result["resource.languages_valueset"], ["EN", "DE"])
        self.assertEqual(result["resource.number_type"], "integer")
        self.assertFalse(any("$defs" in key for key in result))

    def test_conditional_fields_are_extracted_once_without_predicate_values(self):
        schema = {"allOf": [
            {"type": "object", "title": "Resource", "properties": {
                "kind": {"type": "string", "title": "Kind", "enum": ["Study", "Document"]}, "detail": True}},
            {"if": {"properties": {"kind": {"enum": ["Document"]}, "predicateOnly": {"type": "string"}}},
             "then": {"properties": {"detail": {"type": "string", "title": "Details", "input_help": "Help"}}, "required": ["detail"]},
             "else": {"properties": {"detail": False}}},
            {"if": {}, "then": {"properties": {"detail": {"minLength": 1}}}},
        ]}
        records = []
        extract_json_schema_properties(schema, records)
        result = convert_i18n(records)
        self.assertEqual(len(records), 3)
        self.assertEqual(result["resource.detail"], "Details")
        self.assertEqual(result["resource.detail_short_input_help"], "Help")
        self.assertEqual(result["resource.kind_valueset"], ["Study", "Document"])
        self.assertNotIn("resource.predicateOnly", result)
        self.assertEqual(result["resource.detail_cardinality"], "0..1")

    def test_array_item_conditions_do_not_replace_array_metadata(self):
        result = translate({"type": "object", "required": ["people"], "properties": {
            "people": {"type": "array", "title": "People", "minItems": 2, "items": {
                "type": "object", "properties": {"name": True}, "allOf": [{
                    "if": {}, "then": {"properties": {"name": {"type": "string", "title": "Name"}}}}]}}}})
        self.assertEqual(result["resource.people"], "People")
        self.assertEqual(result["resource.people_cardinality"], "2..*")
        self.assertEqual(result["resource.people.name"], "Name")

    def test_explicit_metadata_overrides_inference_and_expands_iso_placeholder(self):
        result = translate({"type": "object", "properties": {"field": {
            "type": "string", "title": "Inferred", "display_name": "Explicit [RESOURCE]",
            "description": "About the [RESOURCE]", "additional_information": "More about [RESOURCE]",
            "short_input_help": "Explicit help", "input_help": "Inferred help",
            "input_example": "Explicit example", "example": "Inferred example",
            "data_type": "CodeableConcept", "cardinality": "1..1, if Resource.flag == 'Yes'; otherwise 0..0",
            "allowed_values": ["Language names from the ISO 639-1 list"], "enum": ["Wrong"],
        }}})
        self.assertEqual(result["resource.field"], "Explicit {{resource_type, lowercase}}")
        self.assertEqual(result["resource.field_type"], "CodeableConcept")
        self.assertEqual(result["resource.field_cardinality"], '1..1, if Resource.flag == "Yes"; otherwise 0..0')
        self.assertEqual(result["resource.field_additional_information"], "More about {{resource_type, lowercase}}")
        self.assertEqual(result["resource.field_short_input_help"], "Explicit help")
        self.assertEqual(result["resource.field_placeholder"], "Explicit example")
        self.assertEqual(result["resource.field_valueset"], ISO_639_1_LANGUAGES)

    def test_examples_fallback(self):
        result = translate({"type": "object", "properties": {"code": {"type": "string", "examples": ["A", "B"]}}})
        self.assertEqual(result["resource.code_placeholder"], "A, B")

    def test_extension_groups_and_core_flags_are_extracted(self):
        excluded = {name: {"type": "object", "properties": {"extra": {"type": "string"}}}
                    for name in ["dietAssessment", "chronicDiseasesEpidemiology", "recordLinkage"]}
        result = translate({"type": "object", "properties": {
            **excluded, "customMetadata": {"type": "object", "properties": excluded},
            "design": {"type": "object", "properties": {**excluded,
                "dataSharingPlan": {"type": "object", "properties": {"recordLinkage": {"type": "boolean"}}}}},
            "nutritionalData": {"type": "boolean"}, "chronicDiseases": {"type": "boolean"},
        }})
        for prefix in ["resource", "resource.customMetadata", "resource.design"]:
            for name in excluded:
                self.assertEqual(result[f"{prefix}.{name}.extra_type"], "string")
        self.assertEqual(result["resource.nutritionalData_valueset"], ["Yes", "No"])
        self.assertEqual(result["resource.chronicDiseases_valueset"], ["Yes", "No"])
        self.assertEqual(result["resource.design.dataSharingPlan.recordLinkage_valueset"], ["Yes", "No"])

    def test_invalid_and_recursive_references_fail_clearly(self):
        for ref, message in [("#/$defs/missing", "Unresolved"), ("other.json", "Only local")]:
            with self.subTest(ref=ref), self.assertRaisesRegex(ValueError, message):
                translate({"$ref": ref})
        with self.assertRaisesRegex(ValueError, "Recursive"):
            translate({"$defs": {"node": {"type": "object", "properties": {"child": {"$ref": "#/$defs/node"}}}}, "$ref": "#/$defs/node"})


class PipelineTests(unittest.TestCase):
    def test_art_decor_metadata_survives_conditional_and_simple_schemas(self):
        def concept(path, dtype, comments, **domain):
            return {"type": "item", "property": [{"name": path}], "shortName": path.split(".")[-1],
                    "minimumMultiplicity": "0", "maximumMultiplicity": "1",
                    "valueDomain": [{"type": dtype, **domain}],
                    "desc": [{"language": "en-US", "#text": "<p>" + path.split(".")[-1] + "</p>"}],
                    "comment": [{"language": "en-US", "#text": "<p>" + c + "</p>"} for c in comments]}

        flag = concept("Resource.flag", "boolean", ["Cardinality: 0..1"])
        choice = concept("Resource.choice", "code", [
            "Cardinality: 1..1, if Resource.flag == 'Yes'; otherwise 0..0",
            "Cardinality: 1..1, if Resource.flag == 'True'; otherwise 0..0",
            "Additional information: <b>Keep</b> this note.",
        ], conceptList=[{"concept": [{"name": [{"language": "en-US", "#text": "Only choice"}]}]}])
        source = {"concept": [{"type": "group", "property": [{"name": "Resource"}],
            "minimumMultiplicity": "1", "maximumMultiplicity": "1", "concept": [flag, choice]}]}
        before = copy.deepcopy(source)
        outputs = []
        for conditions in [True, False]:
            schema = JSONSchemaGenerator().from_art_decor(source, parse_conditions=conditions)
            result = translate(schema)
            self.assertEqual(result["resource.choice_type"], "CodeableConcept")
            self.assertEqual(result["resource.choice_valueset"], ["Only choice"])
            self.assertEqual(result["resource.choice_additional_information"], "Keep this note.")
            self.assertEqual(result["resource.choice_cardinality"], '1..1, if Resource.flag == "Yes"; otherwise 0..0')
            outputs.append(result)
        self.assertEqual(outputs[0], outputs[1])
        self.assertEqual(source, before)

    def test_cli_writes_expected_json_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "simple.json"
            source = {"type": "object", "properties": {"name": {"type": "string", "title": "Name"}}}
            path.write_text(json.dumps(source))
            result = subprocess.run([sys.executable, "-B", str(SCRIPT), str(path)], cwd=tmp, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads((Path(tmp) / "simple_i18n.json").read_text())["resource.name"], "Name")
            self.assertEqual(json.loads(path.read_text()), source)

    def test_csv_input_is_rejected_without_overwriting_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample.csv"
            path.write_text("{}")
            output = Path(tmp) / "sample_i18n.json"
            output.write_text("keep this")
            result = subprocess.run([sys.executable, "-B", str(SCRIPT), str(path)], cwd=tmp, capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn("Only JSON Schema input (.json) is supported", result.stderr)
            self.assertNotIn("Traceback", result.stderr)
            self.assertEqual(output.read_text(), "keep this")


if __name__ == "__main__":
    unittest.main()
