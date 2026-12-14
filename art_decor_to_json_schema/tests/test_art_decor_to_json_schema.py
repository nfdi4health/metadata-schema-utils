import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

from art_decor_to_json_schema import JSONSchemaGenerator
from art_decor_to_json_schema.art_decor_to_json_schema import ConversionError


ASSETS = Path(__file__).parent / "assets"
ROOT = Path(__file__).resolve().parents[2]


def item(path, dtype="string", card="0..1", values=None, comments=None):
    domain = {"type": dtype}
    if values is not None:
        domain["conceptList"] = [{"concept": [{"name": [{"language": "en-US", "#text": v}]} for v in values]}]
    return {"type": "item", "shortName": path.split(".")[-1],
            "property": [{"name": path}], "minimumMultiplicity": "0", "maximumMultiplicity": "1",
            "comment": [{"language": "en-US", "#text": "<p><b>Cardinality:</b> " + card + "</p>"}] + (comments or []),
            "valueDomain": [domain]}


def group(path, children, card="0..1"):
    node = item(path, card=card)
    node.pop("valueDomain")
    node.update(type="group", concept=children)
    return node


def dataset(*concepts):
    return {"concept": list(concepts)}


def resource(*concepts):
    return dataset(group("Resource", list(concepts), "1..1"))


def base_schema(schema):
    return schema if "properties" in schema else schema["allOf"][0]


def definitions(schema):
    result = {}

    def walk(value, path=()):
        if not isinstance(value, dict):
            return
        for key, child in value.get("properties", {}).items():
            child_path = path + (key,)
            if isinstance(child, dict) and ("type" in child or "$ref" in child):
                result[child_path] = child
            walk(child, child_path)
        for key in ["items", "if", "then", "else", "not", "contains"]:
            walk(value.get(key), path)
        for key in ["allOf", "anyOf", "oneOf"]:
            for child in value.get(key, []):
                walk(child, path)

    walk(schema)
    return result


class GeneratorTests(unittest.TestCase):
    def validator(self, data, **kwargs):
        schema = JSONSchemaGenerator().from_art_decor(data, **kwargs)
        Draft202012Validator.check_schema(schema)
        return Draft202012Validator(schema)

    def test_metadata_html_unicode_types_and_closed_objects(self):
        title = item("Resource.label", card="1..1")
        title.update(desc=[{"language": "en-US", "#text": "<p>Title &amp; Ünicode</p>"}],
                     rationale=[{"language": "en-US", "#text": "<p>First</p><p>Second</p>"}],
                     operationalization=[{"language": "en-US", "#text": "<p>Help<br/>text</p>"}])
        title["valueDomain"][0]["example"] = [{"#text": "<b>Example</b>"}]
        validator = self.validator(resource(title, item("Resource.count", "quantity", comments=[
            {"language": "en-US", "#text": "Data type in Excel version: unsigned integer"}]),
            item("Resource.link", comments=[{"language": "en-US", "#text": "Data type in Excel version: url"}])))
        prop = validator.schema["properties"]["label"]
        self.assertEqual((prop["title"], prop["description"], prop["input_help"], prop["example"]),
                         ("Title & Ünicode", "First Second", "Help text", "Example"))
        self.assertEqual(validator.schema["properties"]["link"]["format"], "uri")
        self.assertTrue(validator.is_valid({"label": "ok", "count": 0}))
        for value in [{}, {"label": ""}, {"label": "ok", "count": -1}, {"label": "ok", "count": 1.5}, {"label": "ok", "extra": 1}]:
            self.assertFalse(validator.is_valid(value), value)

    def test_enum_single_choice_and_iso_reference(self):
        validator = self.validator(resource(item("Resource.kind", "code", values=["Only"]),
            item("Resource.language", "code", values=["Language names from the ISO 639-1 list"])))
        self.assertTrue(validator.is_valid({"kind": "Only", "language": "EN (English)"}))
        self.assertFalse(validator.is_valid({"kind": "Other"}))
        self.assertFalse(validator.is_valid({"language": "not a language"}))

    def test_repeated_groups_and_bounded_arrays(self):
        validator = self.validator(resource(group("Resource.people", [item("Resource.people.name", card="1..1")], "1..2")))
        for value in [{}, {"people": []}, {"people": [{}]}, {"people": [{"name": "a"}] * 3}]:
            self.assertFalse(validator.is_valid(value), value)
        self.assertTrue(validator.is_valid({"people": [{"name": "a"}, {"name": "b"}]}))

    def test_and_or_precedence_and_quoted_parentheses(self):
        validator = self.validator(resource(item("Resource.a"), item("Resource.b"),
            item("Resource.detail", card="1..1, if Resource.a == ('A (OR B)' OR 'X') AND Resource.b == 'Y' OR Resource.a == 'Z'; otherwise 0..0")))
        for value in [{"a": "A (OR B)", "b": "Y", "detail": "yes"}, {"a": "Z", "detail": "yes"}, {}]:
            self.assertTrue(validator.is_valid(value), value)
        for value in [{"a": "X", "b": "Y"}, {"a": "Z"}, {"a": "X", "detail": "no"}]:
            self.assertFalse(validator.is_valid(value), value)

    def test_grouped_or_expression(self):
        validator = self.validator(resource(item("Resource.a"), item("Resource.b"),
            item("Resource.detail", card="1..1, if (Resource.a == 'A' OR Resource.a == 'B') AND Resource.b == 'C'; otherwise 0..0")))
        self.assertTrue(validator.is_valid({"a": "A"}))
        self.assertFalse(validator.is_valid({"a": "A", "b": "C"}))
        self.assertTrue(validator.is_valid({"a": "B", "b": "C", "detail": "ok"}))

    def test_array_comparisons_and_absent_values(self):
        validator = self.validator(resource(item("Resource.tags", card="0..*"),
            item("Resource.detail", card="1..1, if Resource.tags != 'None'; otherwise 0..0")))
        self.assertTrue(validator.is_valid({}))
        self.assertTrue(validator.is_valid({"tags": ["None", "Other"]}))
        self.assertFalse(validator.is_valid({"tags": ["Other"]}))
        self.assertTrue(validator.is_valid({"tags": ["Other"], "detail": "ok"}))
        self.assertFalse(validator.is_valid({"detail": "no"}))

    def test_boolean_rules_and_duplicate_code_cardinality(self):
        detail = item("Resource.detail", card="1..1, if Resource.flag == 'Yes'; otherwise 0..0")
        detail["comment"].append({"language": "en-US", "#text": "Cardinality: 1..1, if Resource.flag == 'True'; otherwise 0..0"})
        validator = self.validator(resource(item("Resource.flag", "boolean"), detail))
        self.assertTrue(validator.is_valid({"flag": True, "detail": "ok"}))
        self.assertFalse(validator.is_valid({"flag": True}))
        self.assertTrue(validator.is_valid({"flag": False}))
        self.assertFalse(validator.is_valid({"flag": False, "detail": "no"}))

    def test_null_means_absent_or_null(self):
        validator = self.validator(resource(item("Resource.a"), item("Resource.b", card="1..1, if Resource.a != Null; otherwise 0..0")))
        self.assertTrue(validator.is_valid({}))
        self.assertFalse(validator.is_valid({"a": "x"}))
        self.assertTrue(validator.is_valid({"a": "x", "b": "ok"}))

    def test_multibranch_cardinality(self):
        validator = self.validator(resource(item("Resource.kind"), item("Resource.design", card=
            "1..*, if Resource.kind == 'Study'; 0..*, if Resource.kind == 'Registry'; otherwise 0..0")))
        for value in [{"kind": "Study", "design": ["one"]}, {"kind": "Registry", "design": []}, {"kind": "Other"}]:
            self.assertTrue(validator.is_valid(value), value)
        for value in [{"kind": "Study"}, {"kind": "Study", "design": []}, {"kind": "Other", "design": []}]:
            self.assertFalse(validator.is_valid(value), value)

    def test_rules_apply_to_each_array_item(self):
        validator = self.validator(resource(group("Resource.people", [item("Resource.people.type"),
            item("Resource.people.email", card="1..1, if Resource.people.type == 'Contact'; otherwise 0..1")], "0..*")))
        self.assertTrue(validator.is_valid({"people": [{"type": "Contact", "email": "ok"}, {"type": "Other"}]}))
        self.assertFalse(validator.is_valid({"people": [{"type": "Contact"}, {"type": "Other", "email": "wrong person"}]}))

    def test_conditional_definition_is_declared_once_in_base_properties(self):
        field = item("Resource.classification.typeGeneral", "code", values=["Text", "Other"], card=
            "1..1, if Resource.classification.type != 'Study'; otherwise 0..0")
        field["desc"] = [{"language": "en-US", "#text": "Resource format"}]
        validator = self.validator(resource(group("Resource.classification", [
            item("Resource.classification.type"), field])))
        schema = validator.schema
        definition = schema["properties"]["classification"]["properties"]["typeGeneral"]
        condition = schema["allOf"][0]
        self.assertEqual(definition["title"], "Resource format")
        self.assertEqual(definition["type"], "string")
        self.assertEqual(definition["enum"], ["Text", "Other"])
        self.assertEqual(condition["then"]["properties"]["classification"]["properties"]["typeGeneral"], {"minLength": 1})
        self.assertNotIn("title", json.dumps(condition))
        self.assertIs(condition["else"]["properties"]["classification"]["properties"]["typeGeneral"], False)
        for classification, valid in [({"type": "Study"}, True),
                                      ({"type": "Study", "typeGeneral": "Text"}, False),
                                      ({"type": "Study protocol"}, False),
                                      ({"type": "Study protocol", "typeGeneral": "Text"}, True),
                                      ({"type": "Study protocol", "typeGeneral": "Invalid"}, False)]:
            self.assertEqual(validator.is_valid({"classification": classification}), valid)

    def test_conditionally_required_field_keeps_base_definition(self):
        validator = self.validator(resource(item("Resource.kind"), item("Resource.email", card=
            "1..1, if Resource.kind == 'Contact'; otherwise 0..1")))
        self.assertEqual(base_schema(validator.schema)["properties"]["email"]["type"], "string")
        self.assertFalse(validator.is_valid({"kind": "Other", "email": 123}))

    def test_cross_array_rules_constrain_all_target_items(self):
        validator = self.validator(resource(item("Resource.kind"), group("Resource.people", [
            item("Resource.people.name", card="1..1, if Resource.kind == 'Study'; otherwise 0..0")], "0..*")))
        self.assertTrue(validator.is_valid({"kind": "Study", "people": [{"name": "a"}]}))
        self.assertFalse(validator.is_valid({"kind": "Study", "people": [{"name": "a"}, {}]}))
        self.assertTrue(validator.is_valid({"kind": "Other", "people": [{}]}))
        self.assertFalse(validator.is_valid({"kind": "Other", "people": [{"name": "a"}]}))

    def test_nested_arrays_use_nearest_shared_array(self):
        validator = self.validator(resource(group("Resource.teams", [group("Resource.teams.people", [
            item("Resource.teams.people.type"), item("Resource.teams.people.email", card=
                "1..1, if Resource.teams.people.type == 'Contact'; otherwise 0..1")], "0..*")], "0..*")))
        self.assertTrue(validator.is_valid({"teams": [{"people": [{"type": "Contact", "email": "yes"}, {}]}]}))
        self.assertFalse(validator.is_valid({"teams": [{"people": [{"type": "Contact"}, {"email": "no"}]}]}))

    def test_contains_each_role(self):
        validator = self.validator(resource(group("Resource.people", [item("Resource.people.type")],
            "2..*, containing at least one (Resource.people.type == 'Contact') AND containing at least one (Resource.people.type == 'Creator/Author')")))
        self.assertTrue(validator.is_valid({"people": [{"type": "Contact"}, {"type": "Creator/Author"}]}))
        self.assertFalse(validator.is_valid({"people": [{"type": "Contact"}, {"type": "Contact"}]}))

    def test_conditions_can_be_disabled(self):
        validator = self.validator(resource(item("Resource.detail", card="1..1, if Resource.missing == 'yes'; otherwise 0..0")), parse_conditions=False)
        self.assertTrue(validator.is_valid({}))
        self.assertTrue(validator.is_valid({"detail": "optional"}))

    def test_label_language_does_not_change_rule_or_enum_values(self):
        kind = item("Resource.kind", "code", values=["Study"])
        kind["desc"] = [{"language": "en-US", "#text": "Kind"}, {"language": "de-DE", "#text": "Art"}]
        detail = item("Resource.detail", card="1..1, if Resource.kind == 'Study'; otherwise 0..0")
        schema = JSONSchemaGenerator("de-DE").from_art_decor(resource(kind, detail))
        self.assertEqual(base_schema(schema)["properties"]["kind"]["title"], "Art")
        validator = Draft202012Validator(schema)
        self.assertFalse(validator.is_valid({"kind": "Study"}))
        self.assertTrue(validator.is_valid({"kind": "Study", "detail": "ok"}))

    def test_input_order_independent_and_generator_reusable(self):
        core = resource(item("Resource.kind"))
        design = dataset(group("Design", [item("Design.detail", card="1..1, if Resource.kind == 'Study'; otherwise 0..0")]))
        generator = JSONSchemaGenerator()
        self.assertEqual(generator.from_art_decor([core, design]), generator.from_art_decor([design, core]))
        self.assertNotIn("design", generator.from_art_decor(core)["properties"])

    def test_fail_instead_of_silently_losing_constraints(self):
        cases = [({}, "ART-DECOR"),
                 (resource(item("Resource.x", "unknown")), "unsupported data type"),
                 (resource(item("Resource.x", card="1..1, if Resource.missing == 'yes'; otherwise 0..0")), "unknown concept"),
                 (resource(item("Resource.x", card="1..1, if Resource.x > 'yes'; otherwise 0..0")), "Unsupported conditional"),
                 (resource(item("Resource.x"), item("Resource.x")), "Duplicate concept"),
                 (resource(item("Resource.group.child")), "Missing parent")]
        for data, message in cases:
            with self.subTest(message=message), self.assertRaisesRegex(ConversionError, message):
                JSONSchemaGenerator().from_art_decor(data)

    def test_zero_cardinality_forbids_field(self):
        validator = self.validator(resource(item("Resource.x", card="0..0")))
        self.assertTrue(validator.is_valid({}))
        self.assertFalse(validator.is_valid({"x": "no"}))


class FullDatasetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.datasets = [json.loads((ASSETS / (name + ".json")).read_text()) for name in ["core", "design"]]
        cls.generator = JSONSchemaGenerator()
        cls.schema = cls.generator.from_art_decor(cls.datasets)
        cls.base = base_schema(cls.schema)
        cls.validator = Draft202012Validator(cls.schema)

    def base_record(self):
        return {"classification": {"type": "Dataset"}, "titles": [{"text": "Example", "language": "EN (English)"}],
                "descriptions": [{"text": "Example description", "language": "EN (English)"}],
                "provenance": {"dataSource": "Manually collected"},
                "contributors": [
                    {"nameType": "Personal", "personal": {"givenName": "A", "familyName": "Author", "type": "Creator/Author"}},
                    {"nameType": "Personal", "personal": {"givenName": "C", "familyName": "Contact", "type": "Contact"}, "email": "contact@example.org"}],
                "nonStudyDetails": {"useRights": {"label": "Unknown"}}}

    def assertValid(self, record):
        self.assertEqual([], [error.message for error in self.validator.iter_errors(record)])

    def test_schema_is_valid_and_all_core_design_concepts_are_present(self):
        Draft202012Validator.check_schema(self.schema)
        self.assertEqual(len(self.generator.nodes), 184)
        fields = definitions(self.schema)
        self.assertEqual(set(fields), set(self.generator.nodes) - {()})
        self.assertNotIn("data_source", self.base["properties"]["provenance"]["properties"])
        self.assertIn(("design", "dataSource", "imaging"), fields)

    def test_valid_dataset_and_required_contributor_contact(self):
        record = self.base_record()
        self.assertValid(record)
        del record["contributors"][1]["email"]
        self.assertFalse(self.validator.is_valid(record))
        record["contributors"][0]["email"] = "other@example.org"
        self.assertFalse(self.validator.is_valid(record))

    def test_creator_and_contact_must_both_be_present(self):
        record = self.base_record()
        record["contributors"][0]["personal"]["type"] = "Other"
        self.assertFalse(self.validator.is_valid(record))

    def test_contributor_role_messages_match_previous_postprocessor(self):
        rules = self.base["properties"]["contributors"]["allOf"]
        self.assertEqual(len(rules), 2)
        self.assertEqual({rule["contains"]["errorMessage"] for rule in rules}, {
            'At least one contributor of type "Creator/Author" is required',
            'At least one contributor of type "Contact" is required',
        })

    def test_name_type_cannot_be_satisfied_by_another_contributor(self):
        record = self.base_record()
        record["contributors"][0]["nameType"] = "Organisational"
        self.assertFalse(self.validator.is_valid(record))

    def test_new_source_values_and_wrong_conditional_reference_are_supported(self):
        record = self.base_record()
        record["idsAlternative"] = [{"identifier": "123", "scheme": "CTIS"}]
        self.assertValid(record)
        record["classification"] = {"type": "Data dictionary", "typeGeneral": "Other"}
        self.assertFalse(self.validator.is_valid(record))
        record["harmonisedDataDictionary"] = True
        self.assertValid(record)

    def test_design_only_allowed_for_relevant_resource_types(self):
        record = self.base_record()
        record["design"] = {}
        self.assertFalse(self.validator.is_valid(record))

    def test_study_and_data_collection_have_different_design_cardinalities(self):
        record = self.study_record()
        self.assertValid(record)
        record["design"]["studyDesign"] = []
        self.assertFalse(self.validator.is_valid(record))
        record["classification"]["type"] = "Data collection event"
        self.assertValid(record)

    def study_record(self):
        record = self.base_record()
        record["classification"]["type"] = "Study"
        del record["nonStudyDetails"]
        record["design"] = {
            "studyDesign": ["Population-based design"], "groupsOfDiseases": {"generally": ["Unknown"]}, "subject": "Person",
            "administrativeInformation": {"status": "At the planning stage"},
            "population": {"countries": ["DE"]},
            "dataSharingPlan": {"generally": "Undecided, it is not yet known if data will be made available"}}
        return record

    def test_extensions_are_nested_under_custom_metadata(self):
        extensions = [dataset(group(name, [item(name + ".child")])) for name in
                   ["DietAssessment", "ChronicDiseasesEpidemiology", "RecordLinkage"]]
        generator = JSONSchemaGenerator()
        schema = generator.from_art_decor(self.datasets + extensions)
        custom = base_schema(schema)["properties"]["customMetadata"]
        self.assertEqual(set(custom["properties"]), {"dietAssessment", "chronicDiseasesEpidemiology", "recordLinkage"})
        self.assertEqual(generator.warnings, [])
        self.assertNotIn("customMetadata", self.base["properties"])


class CustomMetadataDatasetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.datasets = [json.loads((ASSETS / (name + ".json")).read_text())
                        for name in ["core", "design", "nutri", "chronicdiseases", "recordlinkage"]]
        cls.generator = JSONSchemaGenerator()
        cls.schema = cls.generator.from_art_decor(cls.datasets)
        cls.validator = Draft202012Validator(cls.schema)

    def study_record(self):
        return FullDatasetTests.study_record(self)

    def base_record(self):
        return FullDatasetTests.base_record(self)

    def diet_assessment(self):
        return {"instrument": "Diet history", "mode": ["Self-administered"],
                "device": ["Paper-based"], "portionSizeEstimation": ["None"],
                "referencePeriod": {"unit": "Days", "number": 1}, "repeat": False,
                "validity": False, "reliability": False, "dietarySupplements": False}

    def chronic_disease(self):
        return {"commonChronicDiseaseName": "Malignant neoplasms (C00-C97)",
                "dataCollected": "Prevalent", "informationSources": ["Administrative databases"]}

    def assertValid(self, record):
        self.assertEqual([], [error.message for error in self.validator.iter_errors(record)])

    def test_all_concepts_and_conditions_use_custom_metadata_paths(self):
        Draft202012Validator.check_schema(self.schema)
        self.assertEqual(len(self.generator.nodes), 215)
        self.assertEqual(set(definitions(self.schema)), set(self.generator.nodes) - {()})
        base = base_schema(self.schema)
        custom = base["properties"]["customMetadata"]
        for name in ["dietAssessment", "chronicDiseasesEpidemiology", "recordLinkage"]:
            self.assertIsInstance(custom["properties"][name], dict)
            self.assertNotIn(name, base["properties"])
        self.assertEqual(self.generator.warnings, [])

    def test_container_is_optional_until_a_group_is_required(self):
        record = self.study_record()
        self.assertValid(record)
        record["customMetadata"] = {}
        self.assertValid(record)
        record["nutritionalData"] = True
        self.assertFalse(self.validator.is_valid(record))
        del record["customMetadata"]
        self.assertFalse(self.validator.is_valid(record))

    def test_nutrition_requires_nonempty_assessments_and_respects_flag(self):
        record = self.study_record()
        record["nutritionalData"] = True
        record["customMetadata"] = {"dietAssessment": [self.diet_assessment()]}
        self.assertValid(record)
        record["customMetadata"]["dietAssessment"] = []
        self.assertFalse(self.validator.is_valid(record))
        record["nutritionalData"] = False
        record["customMetadata"]["dietAssessment"] = [self.diet_assessment()]
        self.assertFalse(self.validator.is_valid(record))

    def test_diet_assessment_conditions_apply_to_each_array_item(self):
        record = self.study_record()
        record["nutritionalData"] = True
        first = self.diet_assessment()
        first["repeat"] = True
        second = self.diet_assessment()
        second.update(repeat=True, repeatFrequency=2)
        record["customMetadata"] = {"dietAssessment": [first, second]}
        self.assertFalse(self.validator.is_valid(record))
        first["repeatFrequency"] = 1
        self.assertValid(record)
        first["instrument"] = "Food frequency questionnaire (FFQ)"
        self.assertFalse(self.validator.is_valid(record))
        first["ffqItemsNumber"] = 10
        self.assertValid(record)

    def test_chronic_diseases_require_data_and_enforce_choices(self):
        record = self.study_record()
        record["chronicDiseases"] = True
        self.assertFalse(self.validator.is_valid(record))
        record["customMetadata"] = {"chronicDiseasesEpidemiology": [self.chronic_disease()]}
        self.assertValid(record)
        record["customMetadata"]["chronicDiseasesEpidemiology"][0]["dataCollected"] = "Invalid"
        self.assertFalse(self.validator.is_valid(record))
        record["customMetadata"]["chronicDiseasesEpidemiology"] = [self.chronic_disease()]
        record["chronicDiseases"] = False
        self.assertFalse(self.validator.is_valid(record))

    def test_record_linkage_uses_design_flag_and_legal_basis_condition(self):
        record = self.study_record()
        record["design"]["dataSharingPlan"]["recordLinkage"] = True
        self.assertFalse(self.validator.is_valid(record))
        record["customMetadata"] = {"recordLinkage": {"legalBasis": False}}
        self.assertValid(record)
        record["customMetadata"]["recordLinkage"]["legalBasis"] = True
        self.assertFalse(self.validator.is_valid(record))
        record["customMetadata"]["recordLinkage"]["legalBasisDetails"] = "Legal basis details"
        self.assertValid(record)
        record["design"]["dataSharingPlan"]["recordLinkage"] = False
        self.assertFalse(self.validator.is_valid(record))

    def test_all_three_groups_can_be_present_together_in_any_input_order(self):
        record = self.study_record()
        record.update(nutritionalData=True, chronicDiseases=True)
        record["design"]["dataSharingPlan"]["recordLinkage"] = True
        record["customMetadata"] = {"dietAssessment": [self.diet_assessment()],
                                    "chronicDiseasesEpidemiology": [self.chronic_disease()],
                                    "recordLinkage": {}}
        self.assertValid(record)
        reverse = JSONSchemaGenerator().from_art_decor(list(reversed(self.datasets)))
        Draft202012Validator(reverse).validate(record)

    def test_simple_schema_keeps_complete_group_definitions(self):
        schema = JSONSchemaGenerator().from_art_decor(self.datasets, parse_conditions=False)
        Draft202012Validator.check_schema(schema)
        custom = schema["properties"]["customMetadata"]
        self.assertEqual(custom["properties"]["dietAssessment"]["type"], "array")
        self.assertEqual(custom["properties"]["chronicDiseasesEpidemiology"]["type"], "array")
        self.assertEqual(custom["properties"]["recordLinkage"]["type"], "object")

    def test_root_short_names_work_without_declared_property_names(self):
        sources = []
        for root, name in [("DietAssessment", "diet_assessment"),
                           ("ChronicDiseasesEpidemiology", "chronic_diseases_epidemiology"),
                           ("RecordLinkage", "record_linkage")]:
            node = group(root, [item(root + ".child")])
            node.pop("property")
            node["shortName"] = name
            node["concept"][0].pop("property")
            sources.append(dataset(node))
        schema = JSONSchemaGenerator().from_art_decor(sources)
        self.assertEqual(set(schema["properties"]["customMetadata"]["properties"]),
                         {"dietAssessment", "chronicDiseasesEpidemiology", "recordLinkage"})

    def test_unconditional_group_requirement_also_requires_container(self):
        schema = JSONSchemaGenerator().from_art_decor(dataset(group("RecordLinkage", [], "1..1")))
        validator = Draft202012Validator(schema)
        self.assertFalse(validator.is_valid({}))
        self.assertFalse(validator.is_valid({"customMetadata": {}}))
        self.assertTrue(validator.is_valid({"customMetadata": {"recordLinkage": {}}}))


class CLITests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-m", "art_decor_to_json_schema", *map(str, args)],
                              cwd=ROOT, capture_output=True, text=True)

    def test_merges_files_and_includes_extension(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "schema.json"
            extension = Path(tmp) / "nutri.json"
            extension.write_text(json.dumps(dataset(group("DietAssessment", []))))
            result = self.run_cli(ASSETS / "core.json", ASSETS / "design.json", extension, "-o", output)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertNotIn("Ignoring", result.stderr)
            schema = json.loads(output.read_text())
            Draft202012Validator.check_schema(schema)
            self.assertIn("dietAssessment", base_schema(schema)["properties"]["customMetadata"]["properties"])

    def test_errors_leave_existing_output_untouched(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "schema.json"
            output.write_text("keep this")
            invalid = Path(tmp) / "invalid.json"
            invalid.write_text('{"concept": []}')
            result = self.run_cli(invalid, "-o", output)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(output.read_text(), "keep this")
            result = self.run_cli(ASSETS / "core.json", "-o", ASSETS / "core.json")
            self.assertEqual(result.returncode, 2)
            self.assertIn("overwrite an input", result.stderr)

    def test_direct_script_and_postprocessor(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "schema.json"
            post = Path(tmp) / "post.py"
            post.write_text('def postprocess(schema):\n    schema["title"] = "Custom"\n    return schema\n')
            result = subprocess.run([sys.executable, str(ROOT / "art_decor_to_json_schema/art_decor_to_json_schema.py"),
                                     str(ASSETS / "core.json"), "-o", str(output), "-p", str(post)],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(output.read_text())["title"], "Custom")


if __name__ == "__main__":
    unittest.main()
