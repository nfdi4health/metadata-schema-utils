import os
import unittest
import json


from .. import DataverseTSVGenerator

assets_dir = os.path.join(os.path.dirname(__file__), "assets")


class TestDataverseTSVGenerator(unittest.TestCase):
    def test_compound_field(self):
        with open(os.path.join(assets_dir, "compound_field.json")) as f:
            test_json = json.load(f)

        tsv_generator = DataverseTSVGenerator("compound_field")
        tsv_generator.from_json_schema(test_json)

        self.assertEqual(
            tsv_generator.tsv["datasetField"],
            [
                {
                    "name": "compound_field.compound_superfield",
                    "title": "Compound field",
                    "description": "",
                    "watermark": "",
                    "fieldType": "none",
                    "displayOrder": 0,
                    "advancedSearchField": "FALSE",
                    "allowControlledVocabulary": "FALSE",
                    "allowmultiples": "FALSE",
                    "facetable": "FALSE",
                    "displayoncreate": "TRUE",
                    "required": "FALSE",
                    "parent": "",
                    "metadatablock_id": "compound_field",
                },
                {
                    "name": "compound_field.compound_superfield.compound_subfield",
                    "title": "Subfield",
                    "description": "",
                    "watermark": "",
                    "fieldType": "text",
                    "displayOrder": 1,
                    "advancedSearchField": "TRUE",
                    "allowControlledVocabulary": "FALSE",
                    "allowmultiples": "FALSE",
                    "facetable": "FALSE",
                    "displayoncreate": "TRUE",
                    "required": "FALSE",
                    "parent": "compound_field.compound_superfield",
                    "metadatablock_id": "compound_field",
                },
            ],
        )

    def test_compound_field_nested(self):
        with open(os.path.join(assets_dir, "compound_field_nested.json")) as f:
            test_json = json.load(f)

        tsv_generator = DataverseTSVGenerator("compound_field_nested")
        tsv_generator.from_json_schema(test_json)

        self.assertEqual(
            tsv_generator.tsv["datasetField"],
            [
                {
                    "name": "compound_field_nested.compound_superfield",
                    "title": "Compound field",
                    "description": "",
                    "watermark": "",
                    "fieldType": "none",
                    "displayOrder": 0,
                    "advancedSearchField": "FALSE",
                    "allowControlledVocabulary": "FALSE",
                    "allowmultiples": "FALSE",
                    "facetable": "FALSE",
                    "displayoncreate": "TRUE",
                    "required": "FALSE",
                    "parent": "",
                    "metadatablock_id": "compound_field_nested",
                },
                {
                    "name": "compound_field_nested.compound_superfield.compound_subfield",
                    "title": "Subfield",
                    "description": "Subfield description.",
                    "watermark": "",
                    "fieldType": "none",
                    "displayOrder": 1,
                    "advancedSearchField": "FALSE",
                    "allowControlledVocabulary": "FALSE",
                    "allowmultiples": "FALSE",
                    "facetable": "FALSE",
                    "displayoncreate": "TRUE",
                    "required": "FALSE",
                    "parent": "compound_field_nested.compound_superfield",
                    "metadatablock_id": "compound_field_nested",
                },
                {
                    "name": "compound_field_nested.compound_superfield.compound_subfield.compound_subsubfield",
                    "title": "Subsubfield",
                    "description": "Subsubfield description.",
                    "watermark": "",
                    "fieldType": "text",
                    "displayOrder": 2,
                    "advancedSearchField": "TRUE",
                    "allowControlledVocabulary": "FALSE",
                    "allowmultiples": "FALSE",
                    "facetable": "FALSE",
                    "displayoncreate": "TRUE",
                    "required": "FALSE",
                    "parent": "compound_field_nested.compound_superfield.compound_subfield",
                    "metadatablock_id": "compound_field_nested",
                },
                {
                    "name": "compound_field_nested.compound_superfield.compound_subfield2",
                    "title": "Subfield 2",
                    "description": "Subfield description 2.",
                    "watermark": "",
                    "fieldType": "text",
                    "displayOrder": 3,
                    "advancedSearchField": "TRUE",
                    "allowControlledVocabulary": "FALSE",
                    "allowmultiples": "FALSE",
                    "facetable": "FALSE",
                    "displayoncreate": "TRUE",
                    "required": "FALSE",
                    "parent": "compound_field_nested.compound_superfield",
                    "metadatablock_id": "compound_field_nested",
                },
            ],
        )

    def test_compound_field_nested_flatten(self):
        with open(os.path.join(assets_dir, "compound_field_nested.json")) as f:
            test_json = json.load(f)

        tsv_generator = DataverseTSVGenerator("compound_field_nested", flatten=True)
        tsv_generator.from_json_schema(test_json)

        self.assertEqual(
            tsv_generator.tsv["datasetField"],
            [
                {
                    "name": "compound_field_nested.compound_superfield",
                    "title": "Compound field",
                    "description": "",
                    "watermark": "",
                    "fieldType": "none",
                    "displayOrder": 0,
                    "advancedSearchField": "FALSE",
                    "allowControlledVocabulary": "FALSE",
                    "allowmultiples": "FALSE",
                    "facetable": "FALSE",
                    "displayoncreate": "TRUE",
                    "required": "FALSE",
                    "parent": "",
                    "metadatablock_id": "compound_field_nested",
                },
                # compound_subfield is skipped because it is flattened
                {
                    "name": "compound_field_nested.compound_superfield.compound_subfield.compound_subsubfield",
                    "title": "Subfield: Subsubfield",
                    "description": "Subfield description. Subsubfield description.",
                    "watermark": "",
                    "fieldType": "text",
                    "displayOrder": 1,
                    "advancedSearchField": "TRUE",
                    "allowControlledVocabulary": "FALSE",
                    "allowmultiples": "FALSE",
                    "facetable": "FALSE",
                    "displayoncreate": "TRUE",
                    "required": "FALSE",
                    "parent": "compound_field_nested.compound_superfield",
                    "metadatablock_id": "compound_field_nested",
                },
                {
                    "name": "compound_field_nested.compound_superfield.compound_subfield2",
                    "title": "Subfield 2",
                    "description": "Subfield description 2.",
                    "watermark": "",
                    "fieldType": "text",
                    "displayOrder": 2,
                    "advancedSearchField": "TRUE",
                    "allowControlledVocabulary": "FALSE",
                    "allowmultiples": "FALSE",
                    "facetable": "FALSE",
                    "displayoncreate": "TRUE",
                    "required": "FALSE",
                    "parent": "compound_field_nested.compound_superfield",
                    "metadatablock_id": "compound_field_nested",
                },
            ],
        )

    def test_repeatable_compound_field(self):
        with open(os.path.join(assets_dir, "repeatable_compound_field.json")) as f:
            test_json = json.load(f)

        tsv_generator = DataverseTSVGenerator("repeatable_compound_field")
        tsv_generator.from_json_schema(test_json)

        self.assertEqual(
            tsv_generator.tsv["datasetField"],
            [
                {
                    "name": "repeatable_compound_field.compound_superfield",
                    "title": "Compound field",
                    "description": "",
                    "watermark": "",
                    "fieldType": "none",
                    "displayOrder": 0,
                    "advancedSearchField": "FALSE",
                    "allowControlledVocabulary": "FALSE",
                    "allowmultiples": "TRUE",
                    "facetable": "FALSE",
                    "displayoncreate": "TRUE",
                    "required": "FALSE",
                    "parent": "",
                    "metadatablock_id": "repeatable_compound_field",
                },
                {
                    "name": "repeatable_compound_field.compound_superfield.compound_subfield",
                    "title": "Subfield",
                    "description": "",
                    "watermark": "",
                    "fieldType": "text",
                    "displayOrder": 1,
                    "advancedSearchField": "TRUE",
                    "allowControlledVocabulary": "FALSE",
                    "allowmultiples": "FALSE",
                    "facetable": "FALSE",
                    "displayoncreate": "TRUE",
                    "required": "FALSE",
                    "parent": "repeatable_compound_field.compound_superfield",
                    "metadatablock_id": "repeatable_compound_field",
                },
            ],
        )

    def test_repeatable_root_with_compound_field(self):
        with open(
            os.path.join(assets_dir, "repeatable_root_with_compound_field.json")
        ) as f:
            test_json = json.load(f)

        tsv_generator = DataverseTSVGenerator("repeatable_root_with_compound_field")
        tsv_generator.from_json_schema(test_json)

        self.assertEqual(
            tsv_generator.tsv["datasetField"],
            [
                {
                    "name": "repeatable_root_with_compound_field.repeatable_root_with_compound_field",
                    "title": "Root",
                    "description": "",
                    "watermark": "",
                    "fieldType": "none",
                    "displayOrder": 0,
                    "advancedSearchField": "FALSE",
                    "allowControlledVocabulary": "FALSE",
                    "allowmultiples": "TRUE",
                    "facetable": "FALSE",
                    "displayoncreate": "TRUE",
                    "required": "FALSE",
                    "parent": "",
                    "metadatablock_id": "repeatable_root_with_compound_field",
                },
                {
                    "name": "repeatable_root_with_compound_field.repeatable_root_with_compound_field.compound_subfield",
                    "title": "Compound subfield",
                    "description": "",
                    "watermark": "",
                    "fieldType": "text",
                    "displayOrder": 1,
                    "advancedSearchField": "TRUE",
                    "allowControlledVocabulary": "FALSE",
                    "allowmultiples": "FALSE",
                    "facetable": "FALSE",
                    "displayoncreate": "TRUE",
                    "required": "FALSE",
                    "parent": "repeatable_root_with_compound_field.repeatable_root_with_compound_field",
                    "metadatablock_id": "repeatable_root_with_compound_field",
                },
            ],
        )

    def test_repeatable_root_with_compound_field_nested(self):
        with open(
            os.path.join(assets_dir, "repeatable_root_with_compound_field_nested.json")
        ) as f:
            test_json = json.load(f)

        tsv_generator = DataverseTSVGenerator(
            "repeatable_root_with_compound_field_nested"
        )
        tsv_generator.from_json_schema(test_json)

        self.assertEqual(
            tsv_generator.tsv["datasetField"],
            [
                {
                    "name": "repeatable_root_with_compound_field_nested.repeatable_root_with_compound_field_nested",
                    "title": "Root",
                    "description": "",
                    "watermark": "",
                    "fieldType": "none",
                    "displayOrder": 0,
                    "advancedSearchField": "FALSE",
                    "allowControlledVocabulary": "FALSE",
                    "allowmultiples": "TRUE",
                    "facetable": "FALSE",
                    "displayoncreate": "TRUE",
                    "required": "FALSE",
                    "parent": "",
                    "metadatablock_id": "repeatable_root_with_compound_field_nested",
                },
                {
                    "name": "repeatable_root_with_compound_field_nested.repeatable_root_with_compound_field_nested.compound_subfield",
                    "title": "Subfield",
                    "description": "Subfield description.",
                    "watermark": "",
                    "fieldType": "none",
                    "displayOrder": 1,
                    "advancedSearchField": "FALSE",
                    "allowControlledVocabulary": "FALSE",
                    "allowmultiples": "FALSE",
                    "facetable": "FALSE",
                    "displayoncreate": "TRUE",
                    "required": "FALSE",
                    "parent": "repeatable_root_with_compound_field_nested.repeatable_root_with_compound_field_nested",
                    "metadatablock_id": "repeatable_root_with_compound_field_nested",
                },
                {
                    "name": "repeatable_root_with_compound_field_nested.repeatable_root_with_compound_field_nested.compound_subfield.compound_subsubfield",
                    "title": "Subsubfield",
                    "description": "Subsubfield description.",
                    "watermark": "",
                    "fieldType": "text",
                    "displayOrder": 2,
                    "advancedSearchField": "TRUE",
                    "allowControlledVocabulary": "FALSE",
                    "allowmultiples": "FALSE",
                    "facetable": "FALSE",
                    "displayoncreate": "TRUE",
                    "required": "FALSE",
                    "parent": "repeatable_root_with_compound_field_nested.repeatable_root_with_compound_field_nested.compound_subfield",
                    "metadatablock_id": "repeatable_root_with_compound_field_nested",
                },
            ],
        )

    def test_repeatable_root_with_compound_field_nested_flatten(self):
        with open(
            os.path.join(assets_dir, "repeatable_root_with_compound_field_nested.json")
        ) as f:
            test_json = json.load(f)

        tsv_generator = DataverseTSVGenerator(
            "repeatable_root_with_compound_field_nested", flatten=True
        )
        tsv_generator.from_json_schema(test_json)

        self.assertEqual(
            tsv_generator.tsv["datasetField"],
            [
                {
                    "name": "repeatable_root_with_compound_field_nested.repeatable_root_with_compound_field_nested",
                    "title": "Root",
                    "description": "",
                    "watermark": "",
                    "fieldType": "none",
                    "displayOrder": 0,
                    "advancedSearchField": "FALSE",
                    "allowControlledVocabulary": "FALSE",
                    "allowmultiples": "TRUE",
                    "facetable": "FALSE",
                    "displayoncreate": "TRUE",
                    "required": "FALSE",
                    "parent": "",
                    "metadatablock_id": "repeatable_root_with_compound_field_nested",
                },
                # compound_subfield is skipped because it is flattened
                {
                    "name": "repeatable_root_with_compound_field_nested.repeatable_root_with_compound_field_nested.compound_subfield.compound_subsubfield",
                    "title": "Subfield: Subsubfield",
                    "description": "Subfield description. Subsubfield description.",
                    "watermark": "",
                    "fieldType": "text",
                    "displayOrder": 1,
                    "advancedSearchField": "TRUE",
                    "allowControlledVocabulary": "FALSE",
                    "allowmultiples": "FALSE",
                    "facetable": "FALSE",
                    "displayoncreate": "TRUE",
                    "required": "FALSE",
                    "parent": "repeatable_root_with_compound_field_nested.repeatable_root_with_compound_field_nested",
                    "metadatablock_id": "repeatable_root_with_compound_field_nested",
                },
            ],
        )

    def test_repeatable_root_with_string(self):
        with open(os.path.join(assets_dir, "repeatable_root_with_string.json")) as f:
            test_json = json.load(f)

        tsv_generator = DataverseTSVGenerator("repeatable_root_with_string")
        tsv_generator.from_json_schema(test_json)

        self.assertEqual(
            tsv_generator.tsv["datasetField"],
            [
                {
                    "name": "repeatable_root_with_string.repeatable_root_with_string",
                    "title": "Array of strings",
                    "description": "",
                    "watermark": "",
                    "fieldType": "text",
                    "displayOrder": 0,
                    "advancedSearchField": "TRUE",
                    "allowControlledVocabulary": "TRUE",
                    "allowmultiples": "TRUE",
                    "facetable": "TRUE",
                    "displayoncreate": "TRUE",
                    "required": "FALSE",
                    "parent": "",
                    "metadatablock_id": "repeatable_root_with_string",
                }
            ],
        )

    def test_repeatable_root_with_string_minitems(self):
        with open(
            os.path.join(assets_dir, "repeatable_root_with_string_minitems.json")
        ) as f:
            test_json = json.load(f)

        tsv_generator = DataverseTSVGenerator("repeatable_root_with_string_minitems")
        tsv_generator.from_json_schema(test_json)

        self.assertEqual(
            tsv_generator.tsv["datasetField"],
            [
                {
                    "name": "repeatable_root_with_string_minitems.repeatable_root_with_string_minitems",
                    "title": "Array of strings",
                    "description": "",
                    "watermark": "",
                    "fieldType": "text",
                    "displayOrder": 0,
                    "advancedSearchField": "TRUE",
                    "allowControlledVocabulary": "TRUE",
                    "allowmultiples": "TRUE",
                    "facetable": "TRUE",
                    "displayoncreate": "TRUE",
                    "required": "TRUE",
                    "parent": "",
                    "metadatablock_id": "repeatable_root_with_string_minitems",
                }
            ],
        )

    def test_array_props_minitems_required(self):
        with open(os.path.join(assets_dir, "array_props_minitems_required.json")) as f:
            test_json = json.load(f)

        tsv_generator = DataverseTSVGenerator("array_props_minitems_required")
        tsv_generator.from_json_schema(test_json)

        self.assertEqual(
            tsv_generator.tsv["datasetField"],
            [
                {
                    "name": "array_props_minitems_required.strings1",
                    "title": "Array of strings 1",
                    "description": "",
                    "watermark": "",
                    "fieldType": "text",
                    "displayOrder": 0,
                    "advancedSearchField": "TRUE",
                    "allowControlledVocabulary": "TRUE",
                    "allowmultiples": "TRUE",
                    "facetable": "TRUE",
                    "displayoncreate": "TRUE",
                    "required": "FALSE",
                    "parent": "",
                    "metadatablock_id": "array_props_minitems_required",
                },
                {
                    "name": "array_props_minitems_required.strings2",
                    "title": "Array of strings 2",
                    "description": "",
                    "watermark": "",
                    "fieldType": "text",
                    "displayOrder": 1,
                    "advancedSearchField": "TRUE",
                    "allowControlledVocabulary": "TRUE",
                    "allowmultiples": "TRUE",
                    "facetable": "TRUE",
                    "displayoncreate": "TRUE",
                    "required": "TRUE",
                    "parent": "",
                    "metadatablock_id": "array_props_minitems_required",
                },
            ],
        )
