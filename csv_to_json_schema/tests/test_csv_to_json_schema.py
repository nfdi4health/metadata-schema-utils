import unittest
import pandas
import json
import os

from jsonschema import ValidationError, Draft202012Validator

from .. import JSONSchemaGenerator


class TestJSONSchemaGeneratorWithConditionalPrimitiveFields(unittest.TestCase):
    def test_x_eq_y__0_to_star(self):
        df = pandas.DataFrame(
            [
                [
                    "study_data_source",
                    "BackboneElement",
                    "0..1",
                    "no",
                    "-",
                    "Data sources from which study data are generated or extracted.",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "study_data_source.study_data_sources_general",
                    "CodeableConcept",
                    "0..*",
                    "yes",
                    "Biological samples\nAdministrative databases",
                    "Data sources for the study (e.g. biosamples, registries, questionnaires, etc.)",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "study_data_source.study_data_sources_biosamples",
                    "CodeableConcept",
                    '0..*, if study_data_source.study_data_sources_general == "Biological samples"; otherwise 0..0',
                    "yes",
                    "Blood\nBuccal cells",
                    "Biosamples collected in the study",
                    "",
                    "",
                    "",
                    "",
                ],
            ],
            columns=[
                "item",
                "data_type",
                "cardinality",
                "display_on_create",
                "allowed_values",
                "display_name",
                "description",
                "additional_information",
                "short_input_help",
                "input_example",
            ],
        )

        schema = JSONSchemaGenerator().from_csv(df)

        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        validator.validate({"study_data_sources_general": ["Administrative databases"]})
        validator.validate(
            {
                "study_data_sources_general": ["Biological samples"],
                "study_data_sources_biosamples": [],
            }
        )
        validator.validate(
            {
                "study_data_sources_general": ["Biological samples"],
                "study_data_sources_biosamples": ["Blood"],
            }
        )
        validator.validate(
            {
                "study_data_sources_general": ["Biological samples"],
                "study_data_sources_biosamples": ["Blood", "Buccal cells"],
            }
        )
        validator.validate(
            {
                "study_data_sources_general": [
                    "Biological samples",
                    "Administrative databases",
                ],
                "study_data_sources_biosamples": [],
            }
        )
        validator.validate(
            {
                "study_data_sources_general": [
                    "Biological samples",
                    "Administrative databases",
                ],
                "study_data_sources_biosamples": ["Blood"],
            }
        )
        validator.validate(
            {
                "study_data_sources_general": [
                    "Biological samples",
                    "Administrative databases",
                ],
                "study_data_sources_biosamples": ["Blood", "Buccal cells"],
            }
        )
        with self.assertRaises(ValidationError):
            validator.validate({"study_data_sources_biosamples": []})
        with self.assertRaises(ValidationError):
            validator.validate({"study_data_sources_biosamples": ["Blood"]})
        with self.assertRaises(ValidationError):
            validator.validate(
                {
                    "study_data_sources_general": ["Administrative databases"],
                    "study_data_sources_biosamples": [],
                }
            )
        with self.assertRaises(ValidationError):
            validator.validate(
                {
                    "study_data_sources_general": ["Administrative databases"],
                    "study_data_sources_biosamples": ["Blood"],
                }
            )
        with self.assertRaises(ValidationError):
            validator.validate(
                {
                    "study_data_sources_general": ["Administrative databases"],
                    "study_data_sources_biosamples": ["Blood", "Buccal cells"],
                }
            )

    def test_x_neq_y__0_to_1(self):
        df = pandas.DataFrame(
            [
                [
                    "study_design_non_interventional",
                    "BackboneElement",
                    "0..1",
                    "yes",
                    "-",
                    "Information about specific aspects of non-interventional studies/substudies",
                    "",
                    "",
                    "",
                    "",
                ],  # changed original cardinality because we are not testing conditional BackboneElements here
                [
                    "study_design_non_interventional.study_biospecimen_retention",
                    "CodeableConcept",
                    "0..*",
                    "yes",
                    "None retained\nSamples with DNA\nSamples without DNA",
                    "Which biosamples are retained in a biorepository?",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "study_design_non_interventional.study_data_sources_biosamples",
                    "string",
                    '0..1, if study_design_non_interventional.study_biospecimen_retention != "None retained"; otherwise 0..0',
                    "yes",
                    "-",
                    "Specific types of retained biosamples",
                    "",
                    "",
                    "",
                    "",
                ],
            ],
            columns=[
                "item",
                "data_type",
                "cardinality",
                "display_on_create",
                "allowed_values",
                "display_name",
                "description",
                "additional_information",
                "short_input_help",
                "input_example",
            ],
        )

        schema = JSONSchemaGenerator().from_csv(df)

        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        validator.validate({"study_biospecimen_retention": ["None retained"]})
        validator.validate({"study_biospecimen_retention": ["Samples with DNA"]})
        validator.validate(
            {
                "study_biospecimen_retention": ["Samples with DNA"],
                "study_data_sources_biosamples": "text",
            }
        )
        validator.validate({"study_biospecimen_retention": ["Samples without DNA"]})
        validator.validate(
            {
                "study_biospecimen_retention": ["Samples without DNA"],
                "study_data_sources_biosamples": "text",
            }
        )
        validator.validate(
            {"study_biospecimen_retention": ["Samples with DNA", "Samples without DNA"]}
        )
        validator.validate(
            {
                "study_biospecimen_retention": [
                    "Samples with DNA",
                    "Samples without DNA",
                ],
                "study_data_sources_biosamples": "text",
            }
        )
        with self.assertRaises(ValidationError):
            validator.validate(
                {
                    "study_biospecimen_retention": ["None retained"],
                    "study_data_sources_biosamples": "text",
                }
            )

    def test_x_eq_y_OR_z__0_to_1(self):
        df = pandas.DataFrame(
            [
                [
                    "roles",
                    "BackboneElement",
                    "1..*",
                    "yes",
                    "-",
                    "Role(s)",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "roles.role_name_organisational_group_type",
                    "CodeableConcept",
                    "1..1",
                    "yes",
                    "Contact\nCreator/Author\nFunder (public)\nFunder (private)",
                    "Type of the role",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "roles.role_name_organisational_group_type_funding_id",
                    "string",
                    '0..1, if roles.role_name_organisational_group_type == ("Funder (public)" OR "Funder (private)"); otherwise 0..0',
                    "yes",
                    "-",
                    "Funding identifier",
                    "",
                    "",
                    "",
                    "",
                ],
            ],
            columns=[
                "item",
                "data_type",
                "cardinality",
                "display_on_create",
                "allowed_values",
                "display_name",
                "description",
                "additional_information",
                "short_input_help",
                "input_example",
            ],
        )

        schema = JSONSchemaGenerator().from_csv(df)

        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        validator.validate([{"role_name_organisational_group_type": "Contact"}])
        validator.validate(
            [
                {
                    "role_name_organisational_group_type": "Funder (public)",
                    "role_name_organisational_group_type_funding_id": "ABC123",
                }
            ]
        )
        validator.validate(
            [
                {
                    "role_name_organisational_group_type": "Funder (private)",
                    "role_name_organisational_group_type_funding_id": "ABC123",
                }
            ]
        )
        validator.validate([{"role_name_organisational_group_type": "Funder (public)"}])
        validator.validate(
            [{"role_name_organisational_group_type": "Funder (private)"}]
        )
        with self.assertRaises(ValidationError):
            validator.validate(
                [
                    {
                        "role_name_organisational_group_type": "Contact",
                        "role_name_organisational_group_type_funding_id": "ABC123",
                    }
                ]
            )

    def test_x_eq_y_AND_z_eq_a__0_to_1(self):
        df = pandas.DataFrame(
            [
                [
                    "study_design",
                    "BackboneElement",
                    "1..1",
                    "yes",
                    "-",
                    "Characteristics of the [RESOURCE]",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "study_design.study_primary_design",
                    "CodeableConcept",
                    "1..1",
                    "yes",
                    "Non-interventional\nInterventional",
                    "Is it an inteventional or non-interventional study?",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "study_design.study_status",
                    "CodeableConcept",
                    "1..1",
                    "yes",
                    "At the planning stage\nOngoing (I): Recruitment ongoing, but data collection not yet started\nOngoing (II): Recruitment and data collection ongoing\nOngoing (III): Recruitment completed, but data collection ongoing\nOngoing (IV): Recruitment and data collection completed, but data quality management ongoing\nSuspended: Recruitment, data collection, or data quality management, halted, but potentially will resume\nTerminated: Recruitment, data collection, data and quality management halted prematurely and will not resume\nCompleted: Recruitment, data collection, and data quality management completed normally\nOther",
                    "Overall study status",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "study_design.study_status_when_intervention",
                    "CodeableConcept",
                    '0..1, if study_design.study_primary_design == "Interventional" AND study_design.study_status == ("At the planning stage" OR "Ongoing (I): Recruitment ongoing, but data collection not yet started" OR "Ongoing (II): Recruitment and data collection ongoing" OR "Ongoing (III): Recruitment completed, but data collection ongoing" OR "Ongoing (IV): Recruitment and data collection completed, but data quality management ongoing"); otherwise 0..0',
                    "yes",
                    "Intervention ongoing\nIntervention completed, follow-up ongoing",
                    "Do participants receive an intervention?",
                    "",
                    "",
                    "",
                    "",
                ],
            ],
            columns=[
                "item",
                "data_type",
                "cardinality",
                "display_on_create",
                "allowed_values",
                "display_name",
                "description",
                "additional_information",
                "short_input_help",
                "input_example",
            ],
        )

        schema = JSONSchemaGenerator().from_csv(df)

        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        validator.validate(
            {
                "study_primary_design": "Non-interventional",
                "study_status": "At the planning stage",
            }
        )
        validator.validate(
            {
                "study_primary_design": "Interventional",
                "study_status": "Suspended: Recruitment, data collection, or data quality management, halted, but potentially will resume",
            }
        )
        validator.validate(
            {
                "study_primary_design": "Interventional",
                "study_status": "At the planning stage",
            }
        )
        validator.validate(
            {
                "study_primary_design": "Interventional",
                "study_status": "Ongoing (I): Recruitment ongoing, but data collection not yet started",
            }
        )
        validator.validate(
            {
                "study_primary_design": "Interventional",
                "study_status": "At the planning stage",
                "study_status_when_intervention": "Intervention ongoing",
            }
        )
        validator.validate(
            {
                "study_primary_design": "Interventional",
                "study_status": "Ongoing (I): Recruitment ongoing, but data collection not yet started",
                "study_status_when_intervention": "Intervention ongoing",
            }
        )
        with self.assertRaises(ValidationError):
            validator.validate(
                {
                    "study_primary_design": "Non-interventional",
                    "study_status": "At the planning stage",
                    "study_status_when_intervention": "Intervention ongoing",
                }
            )
        with self.assertRaises(ValidationError):
            validator.validate(
                {
                    "study_primary_design": "Interventional",
                    "study_status": "Suspended: Recruitment, data collection, or data quality management, halted, but potentially will resume",
                    "study_status_when_intervention": "Intervention ongoing",
                }
            )

    def test_x_neq_Null_OR_y_neq_Null__1_to_1(self):
        df = pandas.DataFrame(
            [
                [
                    "study_outcomes",
                    "BackboneElement",
                    "0..*",
                    "yes",
                    "-",
                    "Outcome measure(s)",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "study_outcomes.study_outcome_title",
                    "string",
                    "0..1",
                    "yes",
                    "-",
                    "Name of the outcome measure",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "study_outcomes.study_outcome_description",
                    "string",
                    "0..1",
                    "yes",
                    "-",
                    "Description of the outcome measure",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "study_outcomes.study_outcome_type",
                    "CodeableConcept",
                    "1..1, if (study_outcomes.study_outcome_title != Null OR study_outcomes.study_outcome_description != Null); otherwise 0..0",
                    "yes",
                    "Primary\nSecondary\nOther",
                    "Type of the outcome measure",
                    "",
                    "",
                    "",
                    "",
                ],
            ],
            columns=[
                "item",
                "data_type",
                "cardinality",
                "display_on_create",
                "allowed_values",
                "display_name",
                "description",
                "additional_information",
                "short_input_help",
                "input_example",
            ],
        )

        schema = JSONSchemaGenerator().from_csv(df)

        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        validator.validate(
            [{"study_outcome_title": "A title", "study_outcome_type": "Primary"}]
        )
        validator.validate(
            [
                {
                    "study_outcome_title": "A title",
                    "study_outcome_description": "A description",
                    "study_outcome_type": "Primary",
                }
            ]
        )
        validator.validate(
            [
                {
                    "study_outcome_description": "A description",
                    "study_outcome_type": "Primary",
                }
            ]
        )
        with self.assertRaises(ValidationError):
            validator.validate([{"study_outcome_title": "A title"}])
        with self.assertRaises(ValidationError):
            validator.validate(
                [
                    {
                        "study_outcome_title": "A title",
                        "study_outcome_description": "A description",
                    }
                ]
            )
        with self.assertRaises(ValidationError):
            validator.validate([{"study_outcome_description": "A description"}])

    def test_x_eq_y__1_to_star(self):
        df = pandas.DataFrame(
            [
                [
                    "study_design",
                    "BackboneElement",
                    "1..1",
                    "yes",
                    "-",
                    "Characteristics of the [RESOURCE]",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "study_design.study_primary_design",
                    "CodeableConcept",
                    "1..1",
                    "yes",
                    "Non-interventional\nInterventional",
                    "Is it an inteventional or non-interventional study?",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "study_design.study_type",
                    "BackboneElement",
                    "1..1",
                    "no",
                    "-",
                    "Specification of study type",
                    "Group of items providing information about the study type.",
                    "",
                    "",
                    "",
                ],
                [
                    "study_design.study_type.study_type_interventional",
                    "CodeableConcept",
                    '1..*, if study_design.study_primary_design == "Interventional"; otherwise 0..0',
                    "yes",
                    "Single group\nParallel\nCrossover",
                    "Specification of study type",
                    "",
                    "",
                    "",
                    "",
                ],
            ],
            columns=[
                "item",
                "data_type",
                "cardinality",
                "display_on_create",
                "allowed_values",
                "display_name",
                "description",
                "additional_information",
                "short_input_help",
                "input_example",
            ],
        )

        schema = JSONSchemaGenerator().from_csv(df)

        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        validator.validate(
            {"study_primary_design": "Non-interventional", "study_type": {}}
        )
        validator.validate(
            {
                "study_primary_design": "Interventional",
                "study_type": {"study_type_interventional": ["Single group"]},
            }
        )
        validator.validate(
            {
                "study_primary_design": "Interventional",
                "study_type": {
                    "study_type_interventional": ["Single group", "Parallel"]
                },
            }
        )
        with self.assertRaises(ValidationError):
            validator.validate(
                {
                    "study_primary_design": "Non-interventional",
                    "study_type": {"study_type_interventional": ["Single group"]},
                }
            )
        with self.assertRaises(ValidationError):
            validator.validate(
                {"study_primary_design": "Interventional", "study_type": {}}
            )
        with self.assertRaises(ValidationError):
            validator.validate(
                {
                    "study_primary_design": "Interventional",
                    "study_type": {"study_type_interventional": []},
                }
            )

    def test_mixed_operators(self):
        df = pandas.DataFrame(
            [
                [
                    "Resource",
                    "BackboneElement",
                    "1..1",
                    "yes",
                    "-",
                    "Resource",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.resource_type",
                    "CodeableConcept",
                    "1..1",
                    "yes",
                    "Study\nSubstudy/Data collection event\nDataset\nStudy protocol",
                    "Type of the resource",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.provenance",
                    "BackboneElement",
                    "1..1",
                    "no",
                    "-",
                    "Information about provenance aspects of the data entry",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.provenance.data_source",
                    "CodeableConcept",
                    "1..1",
                    "no",
                    "Automatically uploaded: ClinicalTrials.gov\nManually collected",
                    "Source of information about the [RESOURCE]",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.nutritional_data",
                    "boolean",
                    '1..1, if Resource.resource_type == ("Study" OR "Substudy/Data collection event") AND Resource.provenance.data_source != "Manually collected"; otherwise 0..0',
                    "yes",
                    "Yes\nNo",
                    "Nutritional data collected?",
                    "",
                    "",
                    "",
                    "",
                ],
            ],
            columns=[
                "item",
                "data_type",
                "cardinality",
                "display_on_create",
                "allowed_values",
                "display_name",
                "description",
                "additional_information",
                "short_input_help",
                "input_example",
            ],
        )

        schema = JSONSchemaGenerator().from_csv(df)

        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        validator.validate(
            {
                "resource_type": "Study",
                "provenance": {
                    "data_source": "Automatically uploaded: ClinicalTrials.gov"
                },
                "nutritional_data": False,
            }
        )
        validator.validate(
            {
                "resource_type": "Study",
                "provenance": {"data_source": "Manually collected"},
            }
        )
        validator.validate(
            {
                "resource_type": "Substudy/Data collection event",
                "provenance": {
                    "data_source": "Automatically uploaded: ClinicalTrials.gov"
                },
                "nutritional_data": False,
            }
        )
        validator.validate(
            {
                "resource_type": "Substudy/Data collection event",
                "provenance": {"data_source": "Manually collected"},
            }
        )
        validator.validate(
            {
                "resource_type": "Dataset",
                "provenance": {
                    "data_source": "Automatically uploaded: ClinicalTrials.gov"
                },
            }
        )
        validator.validate(
            {
                "resource_type": "Dataset",
                "provenance": {"data_source": "Manually collected"},
            }
        )
        with self.assertRaises(ValidationError):
            validator.validate(
                {
                    "resource_type": "Study",
                    "provenance": {"data_source": "Manually collected"},
                    "nutritional_data": False,
                }
            )
        with self.assertRaises(ValidationError):
            validator.validate(
                {
                    "resource_type": "Study",
                    "provenance": {
                        "data_source": "Automatically uploaded: ClinicalTrials.gov"
                    },
                }
            )
        with self.assertRaises(ValidationError):
            validator.validate(
                {
                    "resource_type": "Substudy/Data collection event",
                    "provenance": {"data_source": "Manually collected"},
                    "nutritional_data": False,
                }
            )
        with self.assertRaises(ValidationError):
            validator.validate(
                {
                    "resource_type": "Substudy/Data collection event",
                    "provenance": {
                        "data_source": "Automatically uploaded: ClinicalTrials.gov"
                    },
                }
            )
        with self.assertRaises(ValidationError):
            validator.validate(
                {
                    "resource_type": "Dataset",
                    "provenance": {
                        "data_source": "Automatically uploaded: ClinicalTrials.gov"
                    },
                    "nutritional_data": False,
                }
            )
        with self.assertRaises(ValidationError):
            validator.validate(
                {
                    "resource_type": "Dataset",
                    "provenance": {"data_source": "Manually collected"},
                    "nutritional_data": False,
                }
            )

    def test_conditional_primitive_in_array(self):
        df = pandas.DataFrame(
            [
                [
                    "Resource",
                    "BackboneElement",
                    "1..1",
                    "yes",
                    "-",
                    "Resource",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.resourceDesign",
                    "BackboneElement",
                    "1..1",
                    "yes",
                    "-",
                    "Characteristics of the [RESOURCE]",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.resourceDesign.resourceOutcomes",
                    "BackboneElement",
                    "0..*",
                    "yes",
                    "-",
                    "Outcome measure(s)",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.resourceDesign.resourceOutcomes.title",
                    "string",
                    "0..1",
                    "yes",
                    "-",
                    "Name of the outcome measure",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.resourceDesign.resourceOutcomes.description",
                    "string",
                    "0..1",
                    "yes",
                    "-",
                    "Description of the outcome measure",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.resourceDesign.resourceOutcomes.type",
                    "CodeableConcept",
                    "1..1, if (Resource.resourceDesign.resourceOutcomes.title != Null OR Resource.resourceDesign.resourceOutcomes.description != Null); otherwise 0..0",
                    "yes",
                    "Primary\nSecondary\nOther ",
                    "Type of the outcome measure",
                    "",
                    "",
                    "",
                    "",
                ],
            ],
            columns=[
                "item",
                "data_type",
                "cardinality",
                "display_on_create",
                "allowed_values",
                "display_name",
                "description",
                "additional_information",
                "short_input_help",
                "input_example",
            ],
        )

        schema = JSONSchemaGenerator().from_csv(df)

        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        validator.validate(
            {
                "resourceDesign": {
                    "resourceOutcomes": [{"title": "Outcome", "type": "Primary"}]
                }
            }
        )
        validator.validate(
            {
                "resourceDesign": {
                    "resourceOutcomes": [{"description": "Text", "type": "Primary"}]
                }
            }
        )
        validator.validate(
            {
                "resourceDesign": {
                    "resourceOutcomes": [
                        {"title": "Outcome", "description": "Text", "type": "Primary"}
                    ]
                }
            }
        )
        validator.validate(
            {
                "resourceDesign": {
                    "resourceOutcomes": [{"title": "Outcome", "type": "Primary"}, {}]
                }
            }
        )
        with self.assertRaises(ValidationError):
            validator.validate(
                {"resourceDesign": {"resourceOutcomes": [{"title": "Outcome"}]}}
            )
        with self.assertRaises(ValidationError):
            validator.validate(
                {"resourceDesign": {"resourceOutcomes": [{"description": "Text"}]}}
            )
        with self.assertRaises(ValidationError):
            validator.validate(
                {
                    "resourceDesign": {
                        "resourceOutcomes": [
                            {"title": "Outcome", "description": "Text"}
                        ]
                    }
                }
            )
        with self.assertRaises(ValidationError):
            validator.validate(
                {
                    "resourceDesign": {
                        "resourceOutcomes": [{"title": "Outcome", "type": "Tertiary"}]
                    }
                }
            )
        with self.assertRaises(ValidationError):
            validator.validate(
                {
                    "resourceDesign": {
                        "resourceOutcomes": [
                            {"title": "Outcome", "type": "Primary"},
                            {"title": "Outcome"},
                        ]
                    }
                }
            )

    def test_conditional_cardinality_1_to_1_otherwise_0_to_1(self):
        df = pandas.DataFrame(
            [
                [
                    "Resource",
                    "BackboneElement",
                    "1..1",
                    "yes",
                    "-",
                    "Resource",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.type",
                    "CodeableConcept",
                    "1..1",
                    "yes",
                    "Study\nSubstudy/Data collection event\nRegistry\nDataset\nStudy protocol",
                    "Type of the resource",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.resourceDesign",
                    "BackboneElement",
                    '1..1, if Resource.type == ("Study" OR "Substudy/Data collection event" OR "Registry" OR "Secondary data source"); otherwise 0..0',
                    "yes",
                    "-",
                    "Characteristics of the [RESOURCE]",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.resourceDesign.administrativeInformation",
                    "BackboneElement",
                    '1..1, if Resource.type == ("Study" OR "Substudy/Data collection event"); otherwise 0..1',
                    "yes",
                    "-",
                    "Admin info",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.resourceDesign.administrativeInformation.status",
                    "CodeableConcept",
                    '1..1,  if Resource.type == ("Study" OR "Substudy/Data collection event"); otherwise 0..0',
                    "yes",
                    "Ongoing\nStopped",
                    "Overall [RESOURCE] status",
                    "",
                    "",
                    "",
                    "",
                ],
            ],
            columns=[
                "item",
                "data_type",
                "cardinality",
                "display_on_create",
                "allowed_values",
                "display_name",
                "description",
                "additional_information",
                "short_input_help",
                "input_example",
            ],
        )

        schema = JSONSchemaGenerator().from_csv(df)

        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        validator.validate(
            {
                "type": "Study",
                "resourceDesign": {"administrativeInformation": {"status": "Ongoing"}},
            }
        )
        validator.validate(
            {"type": "Registry", "resourceDesign": {"administrativeInformation": {}}}
        )
        validator.validate({"type": "Registry", "resourceDesign": {}})
        with self.assertRaises(ValidationError):
            validator.validate(
                {"type": "Study", "resourceDesign": {"administrativeInformation": {}}}
            )
        with self.assertRaises(ValidationError):
            validator.validate({"type": "Study", "resourceDesign": {}})
        with self.assertRaises(ValidationError):
            validator.validate({"type": "Study"})
        with self.assertRaises(ValidationError):
            validator.validate(
                {
                    "type": "Dataset",
                    "resourceDesign": {
                        "administrativeInformation": {"status": "Ongoing"}
                    },
                }
            )
        with self.assertRaises(ValidationError):
            validator.validate(
                {
                    "type": "Registry",
                    "resourceDesign": {
                        "administrativeInformation": {"status": "Ongoing"}
                    },
                }
            )
        with self.assertRaises(ValidationError):
            validator.validate({"type": "Registry"})

    def test_conditional_cardinality_in_array_depending_on_0_to_1_property_nested(self):
        df = pandas.DataFrame(
            [
                [
                    "Resource",
                    "BackboneElement",
                    "1..1",
                    "yes",
                    "-",
                    "Resource",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.design",
                    "BackboneElement",
                    "1..1",
                    "yes",
                    "-",
                    "Characteristics of the [RESOURCE]",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.design.dataSource",
                    "BackboneElement",
                    "1..1",
                    "yes",
                    "-",
                    "Group of items providing information about data sources from which the data of the [RESOURCE] are generated or extracted.",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.design.dataSource.general",
                    "string",
                    "0..*",
                    "yes",
                    "Administrative databases\nOmics technology",
                    "Different types of data sources from which the data of the [RESOURCE] are generated or extracted.",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.design.dataSource.omics",
                    "string",
                    '0..*, if Resource.design.dataSource.general == "Omics technology"; otherwise 0..0',
                    "yes",
                    "Biomarkers\nGenomics",
                    "Omics technology used",
                    "",
                    "",
                    "",
                    "",
                ],
            ],
            columns=[
                "item",
                "data_type",
                "cardinality",
                "display_on_create",
                "allowed_values",
                "display_name",
                "description",
                "additional_information",
                "short_input_help",
                "input_example",
            ],
        )

        schema = JSONSchemaGenerator().from_csv(df)

        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        validator.validate(
            {"design": {"dataSource": {"general": ["Administrative databases"]}}}
        )
        validator.validate(
            {"design": {"dataSource": {"general": ["Omics technology"]}}}
        )
        validator.validate(
            {
                "design": {
                    "dataSource": {
                        "general": ["Omics technology"],
                        "omics": ["Biomarkers"],
                    }
                }
            }
        )
        with self.assertRaises(ValidationError):
            validator.validate(
                {
                    "design": {
                        "dataSource": {
                            "general": ["Administrative databases"],
                            "omics": ["Biomarkers"],
                        }
                    }
                }
            )
        with self.assertRaises(ValidationError):
            validator.validate({"design": {"dataSource": {"omics": ["Biomarkers"]}}})
        with self.assertRaises(ValidationError):
            validator.validate(
                {"design": {"dataSource": {"general": [], "omics": ["Biomarkers"]}}}
            )

    def test_conditional_cardinality_in_array_depending_on_0_to_1_property(self):
        df = pandas.DataFrame(
            [
                [
                    "Resource",
                    "BackboneElement",
                    "1..1",
                    "yes",
                    "-",
                    "Resource",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.provenance",
                    "BackboneElement",
                    "0..1",
                    "no",
                    "-",
                    "Provenance aspects of data entry",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.provenance.dataSource",
                    "CodeableConcept",
                    "0..1",
                    "no",
                    "Manually collected\nAutomatically uploaded",
                    "Source of information about the [RESOURCE]",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.design",
                    "BackboneElement",
                    "1..1",
                    "yes",
                    "-",
                    "Characteristics of the [RESOURCE]",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.design.dataSharingPlan",
                    "BackboneElement",
                    "1..1",
                    "yes",
                    "-",
                    "Data sharing strategy of the [RESOURCE]",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.design.dataSharingPlan.recordLinkage",
                    "boolean",
                    '1..1, if Resource.provenance.dataSource == "Manually collected"; otherwise 0..0',
                    "yes",
                    "-",
                    "Record linkage possible?",
                    "",
                    "",
                    "",
                    "",
                ],
            ],
            columns=[
                "item",
                "data_type",
                "cardinality",
                "display_on_create",
                "allowed_values",
                "display_name",
                "description",
                "additional_information",
                "short_input_help",
                "input_example",
            ],
        )

        schema = JSONSchemaGenerator().from_csv(df)

        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        validator.validate(
            {
                "provenance": {"dataSource": "Automatically uploaded"},
                "design": {"dataSharingPlan": {}},
            }
        )
        validator.validate({"provenance": {}, "design": {"dataSharingPlan": {}}})
        validator.validate({"design": {"dataSharingPlan": {}}})
        validator.validate(
            {
                "provenance": {"dataSource": "Manually collected"},
                "design": {"dataSharingPlan": {"recordLinkage": True}},
            }
        )
        with self.assertRaises(ValidationError):
            validator.validate(
                {
                    "provenance": {"dataSource": "Manually collected"},
                    "design": {"dataSharingPlan": {}},
                }
            )
        with self.assertRaises(ValidationError):
            validator.validate(
                {"provenance": {"dataSource": "Manually collected"}, "design": {}}
            )
        with self.assertRaises(ValidationError):
            validator.validate({"provenance": {"dataSource": "Manually collected"}})
        with self.assertRaises(ValidationError):
            validator.validate(
                {
                    "provenance": {},
                    "design": {"dataSharingPlan": {"recordLinkage": True}},
                }
            )
        with self.assertRaises(ValidationError):
            validator.validate({"design": {"dataSharingPlan": {"recordLinkage": True}}})

    @unittest.skip("not implemented yet")
    def test_conditional_cardinality_in_array(self):
        df = pandas.DataFrame(
            [
                [
                    "Resource",
                    "BackboneElement",
                    "1..1",
                    "yes",
                    "-",
                    "Resource",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.contributors",
                    "BackboneElement",
                    "0..*",
                    "yes",
                    "-",
                    "",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.contributors.personal",
                    "BackboneElement",
                    "0..1",
                    "yes",
                    "-",
                    "",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.contributors.personal.type",
                    "CodeableConcept",
                    "1..1",
                    "yes",
                    "Contact\nOther",
                    "",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.contributors.organisational",
                    "BackboneElement",
                    "0..1",
                    "yes",
                    "-",
                    "",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.contributors.organisational.type",
                    "CodeableConcept",
                    "1..1",
                    "yes",
                    "Contact\nOther",
                    "",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.contributors.email",
                    "string",
                    '1..1, if Resource.contributors.organisational.type == "Contact" OR Resource.contributors.personal.type == "Contact"; otherwise 0..1',
                    "yes",
                    "-",
                    "",
                    "",
                    "",
                    "",
                    "",
                ],
            ],
            columns=[
                "item",
                "data_type",
                "cardinality",
                "display_on_create",
                "allowed_values",
                "display_name",
                "description",
                "additional_information",
                "short_input_help",
                "input_example",
            ],
        )

        schema = JSONSchemaGenerator().from_csv(df)

        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        validator.validate(
            {"contributors": [{"personal": {"type": "Contact"}, "email": "test"}]}
        )
        validator.validate(
            {"contributors": [{"organisational": {"type": "Contact"}, "email": "test"}]}
        )
        validator.validate(
            {"contributors": [{"personal": {"type": "Other"}, "email": "test"}]}
        )
        validator.validate(
            {"contributors": [{"organisational": {"type": "Other"}, "email": "test"}]}
        )
        validator.validate({"contributors": [{"personal": {"type": "Other"}}]})
        validator.validate({"contributors": [{"organisational": {"type": "Other"}}]})
        with self.assertRaises(ValidationError):
            validator.validate({"contributors": [{"personal": {"type": "Contact"}}]})
        with self.assertRaises(ValidationError):
            validator.validate(
                {"contributors": [{"organisational": {"type": "Contact"}}]}
            )

    # TODO Add test cases

    @unittest.skip
    def test_x_eq_NULL(self):
        pass

    @unittest.skip
    def test_x_neq_NULL(self):
        pass

    @unittest.skip
    def test_x_neq_y_OR_z(self):
        pass


class TestJSONSchemaGeneratorWithConditionalCompoundFields(unittest.TestCase):
    def test_x_eq_y__0_to_1(self):
        df = pandas.DataFrame(
            [
                [
                    "study_design",
                    "BackboneElement",
                    "1..1",
                    "yes",
                    "-",
                    "Characteristics of the [RESOURCE]",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "study_design.study_primary_design",
                    "CodeableConcept",
                    "1..1",
                    "yes",
                    "Non-interventional\nInterventional",
                    "Is it an inteventional or non-interventional study?",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "study_design.study_design_non_interventional",
                    "BackboneElement",
                    '0..1, if study_design.study_primary_design =="Non-interventional"; otherwise 0..0',
                    "yes",
                    "-",
                    "Information about specific aspects of non-interventional studies/substudies",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "study_design.study_design_non_interventional.study_target_followup_duration",
                    "decimal",
                    "0..1",
                    "yes",
                    "-",
                    "Target follow-up duration",
                    "",
                    "",
                    "",
                    "",
                ],
            ],
            columns=[
                "item",
                "data_type",
                "cardinality",
                "display_on_create",
                "allowed_values",
                "display_name",
                "description",
                "additional_information",
                "short_input_help",
                "input_example",
            ],
        )

        schema = JSONSchemaGenerator().from_csv(df)

        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        validator.validate({"study_primary_design": "Interventional"})
        validator.validate(
            {
                "study_primary_design": "Non-interventional",
                "study_design_non_interventional": {
                    "study_target_followup_duration": 5
                },
            }
        )
        validator.validate(
            {
                "study_primary_design": "Non-interventional",
                "study_design_non_interventional": {},
            }
        )
        validator.validate({"study_primary_design": "Non-interventional"})
        with self.assertRaises(ValidationError):
            validator.validate(
                {
                    "study_primary_design": "Interventional",
                    "study_design_non_interventional": {
                        "study_target_followup_duration": 5
                    },
                }
            )
        with self.assertRaises(ValidationError):
            validator.validate(
                {
                    "study_primary_design": "Interventional",
                    "study_design_non_interventional": {},
                }
            )

    def test_x_eq_y_OR_z__1_to_1(self):
        df = pandas.DataFrame(
            [
                [
                    "Resource",
                    "BackboneElement",
                    "1..1",
                    "yes",
                    "-",
                    "Resource",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.resource_type",
                    "CodeableConcept",
                    "1..1",
                    "yes",
                    "Study\nSubstudy/Data collection event\nDataset\nStudy protocol",
                    "Type of the resource",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.study_design",
                    "BackboneElement",
                    '1..1, if Resource.resource_type == ("Study" OR "Substudy/Data collection event"); otherwise 0..0',
                    "yes",
                    "-",
                    "Characteristics of the [RESOURCE]",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.study_design.study_primary_design",
                    "CodeableConcept",
                    "1..1",
                    "yes",
                    "Non-interventional\nInterventional",
                    "Is it an inteventional or non-interventional study?",
                    "",
                    "",
                    "",
                    "",
                ],
            ],
            columns=[
                "item",
                "data_type",
                "cardinality",
                "display_on_create",
                "allowed_values",
                "display_name",
                "description",
                "additional_information",
                "short_input_help",
                "input_example",
            ],
        )

        schema = JSONSchemaGenerator().from_csv(df)

        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        validator.validate(
            {
                "resource_type": "Study",
                "study_design": {"study_primary_design": "Interventional"},
            }
        )
        validator.validate(
            {
                "resource_type": "Substudy/Data collection event",
                "study_design": {"study_primary_design": "Interventional"},
            }
        )
        validator.validate({"resource_type": "Dataset"})
        validator.validate({"resource_type": "Study protocol"})
        with self.assertRaises(ValidationError):
            validator.validate({"resource_type": "Study", "study_design": {}})
        with self.assertRaises(ValidationError):
            validator.validate({"resource_type": "Study"})
        with self.assertRaises(ValidationError):
            validator.validate(
                {"resource_type": "Substudy/Data collection event", "study_design": {}}
            )
        with self.assertRaises(ValidationError):
            validator.validate({"resource_type": "Substudy/Data collection event"})
        with self.assertRaises(ValidationError):
            validator.validate(
                {
                    "resource_type": "Dataset",
                    "study_design": {"study_primary_design": "Interventional"},
                }
            )
        with self.assertRaises(ValidationError):
            validator.validate({"resource_type": "Dataset", "study_design": {}})
        with self.assertRaises(ValidationError):
            validator.validate(
                {
                    "resource_type": "Study protocol",
                    "study_design": {"study_primary_design": "Interventional"},
                }
            )
        with self.assertRaises(ValidationError):
            validator.validate({"resource_type": "Study protocol", "study_design": {}})

    def test_x_neq_y_OR_z__1_to_1(self):
        df = pandas.DataFrame(
            [
                [
                    "Resource",
                    "BackboneElement",
                    "1..1",
                    "yes",
                    "-",
                    "Resource",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.resource_type",
                    "CodeableConcept",
                    "1..1",
                    "yes",
                    "Study\nSubstudy/Data collection event\nDataset\nStudy protocol",
                    "Type of the resource",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.resource_non_study_details",
                    "BackboneElement",
                    '1..1, if Resource.resource_type != ("Study" OR "Substudy/Data collection event"); otherwise 0..0',
                    "yes",
                    "-",
                    "Detailed information about the [RESOURCE]",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.resource_non_study_details.resource_version",
                    "string",
                    "0..1",
                    "yes",
                    "-",
                    "Version of the [RESOURCE]",
                    "",
                    "",
                    "",
                    "",
                ],
            ],
            columns=[
                "item",
                "data_type",
                "cardinality",
                "display_on_create",
                "allowed_values",
                "display_name",
                "description",
                "additional_information",
                "short_input_help",
                "input_example",
            ],
        )

        schema = JSONSchemaGenerator().from_csv(df)

        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        validator.validate({"resource_type": "Study"})
        validator.validate({"resource_type": "Substudy/Data collection event"})
        validator.validate(
            {
                "resource_type": "Dataset",
                "resource_non_study_details": {"resource_version": "1.0"},
            }
        )
        validator.validate(
            {"resource_type": "Dataset", "resource_non_study_details": {}}
        )
        validator.validate(
            {
                "resource_type": "Study protocol",
                "resource_non_study_details": {"resource_version": "1.0"},
            }
        )
        validator.validate(
            {"resource_type": "Study protocol", "resource_non_study_details": {}}
        )
        with self.assertRaises(ValidationError):
            validator.validate(
                {
                    "resource_type": "Study",
                    "resource_non_study_details": {"resource_version": "1.0"},
                }
            )
        with self.assertRaises(ValidationError):
            validator.validate(
                {"resource_type": "Study", "resource_non_study_details": {}}
            )
        with self.assertRaises(ValidationError):
            validator.validate(
                {
                    "resource_type": "Substudy/Data collection event",
                    "resource_non_study_details": {"resource_version": "1.0"},
                }
            )
        with self.assertRaises(ValidationError):
            validator.validate(
                {
                    "resource_type": "Substudy/Data collection event",
                    "resource_non_study_details": {},
                }
            )
        with self.assertRaises(ValidationError):
            validator.validate({"resource_type": "Dataset"})
        with self.assertRaises(ValidationError):
            validator.validate({"resource_type": "Study protocol"})

    @unittest.skip("not implemented yet")
    def test_x_eq_z_OR_y_AND_a_eq_b_OR_c_eq_d_OR_e__0_to_1(self):
        df = pandas.DataFrame(
            [
                [
                    "Resource",
                    "BackboneElement",
                    "1..1",
                    "yes",
                    "-",
                    "Resource",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.classification",
                    "BackboneElement",
                    "1..1",
                    "yes",
                    "-",
                    "Classification of the resource within the predefined categories",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.classification.type",
                    "CodeableConcept",
                    "1..1",
                    "yes",
                    "Study\nSubstudy/Data collection event\nDataset\nStudy protocol\nRegistry\nSecondary data source",
                    "Type of the resource",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.resourceDesign",
                    "BackboneElement",
                    "1..1",
                    "yes",
                    "-",
                    "Characteristics of the [RESOURCE]",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.resourceDesign.primaryDesign",
                    "CodeableConcept",
                    '1..1, if Resource.classification.type == ("Study" OR "Substudy/Data collection event"); otherwise 0..0',
                    "yes",
                    "Interventional\nNon-interventional",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.resourceDesign.nonInterventional",
                    "BackboneElement",
                    '0..1, if (Resource.classification.type == ("Study" OR "Substudy/Data collection event") AND Resource.resourceDesign.primaryDesign == "Non-interventional") OR Resource.classification.type == ("Registry" OR "Secondary data source"); otherwise 0..0',
                    "yes",
                    "-",
                    "Information about specific aspects of a non-interventional [RESOURCE]",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.resourceDesign.nonInterventional.biospecimenRetention",
                    "CodeableConcept",
                    "0..*",
                    "yes",
                    "None retained\nSamples with DNA\nSamples without DNA",
                    "Which biosamples are retained in a biorepository?",
                    "",
                    "",
                    "",
                    "",
                ],
            ],
            columns=[
                "item",
                "data_type",
                "cardinality",
                "display_on_create",
                "allowed_values",
                "display_name",
                "description",
                "additional_information",
                "short_input_help",
                "input_example",
            ],
        )

        schema = JSONSchemaGenerator().from_csv(df)

        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        validator.validate(
            {
                "classification": {"type": "Study"},
                "resourceDesign": {"primaryDesign": "Interventional"},
            }
        )
        validator.validate(
            {
                "classification": {"type": "Study"},
                "resourceDesign": {"primaryDesign": "Non-interventional"},
            }
        )
        validator.validate(
            {
                "classification": {"type": "Study"},
                "resourceDesign": {
                    "primaryDesign": "Non-interventional",
                    "nonInterventional": {},
                },
            }
        )
        validator.validate(
            {
                "classification": {"type": "Study"},
                "resourceDesign": {
                    "primaryDesign": "Non-interventional",
                    "nonInterventional": {"biospecimenRetention": ["None retained"]},
                },
            }
        )
        validator.validate(
            {
                "classification": {"type": "Registry"},
                "resourceDesign": {"nonInterventional": {}},
            }
        )
        validator.validate(
            {
                "classification": {"type": "Registry"},
                "resourceDesign": {
                    "nonInterventional": {"biospecimenRetention": ["None retained"]}
                },
            }
        )
        with self.assertRaises(ValidationError):
            validator.validate(
                {
                    "classification": {"type": "Study"},
                    "resourceDesign": {
                        "primaryDesign": "Interventional",
                        "nonInterventional": {},
                    },
                }
            )
        with self.assertRaises(ValidationError):
            validator.validate(
                {
                    "classification": {"type": "Study"},
                    "resourceDesign": {
                        "primaryDesign": "Interventional",
                        "nonInterventional": {
                            "biospecimenRetention": ["None retained"]
                        },
                    },
                }
            )

    def test_additional_non_conditional_property(self):
        df = pandas.DataFrame(
            [
                [
                    "Resource",
                    "BackboneElement",
                    "1..1",
                    "yes",
                    "-",
                    "Resource",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.resource_type",
                    "CodeableConcept",
                    "1..1",
                    "yes",
                    "Study\nSubstudy/Data collection event\nDataset\nStudy protocol",
                    "Type of the resource",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.resource_non_study_details",
                    "BackboneElement",
                    '1..1, if Resource.resource_type != ("Study" OR "Substudy/Data collection event"); otherwise 0..0',
                    "yes",
                    "-",
                    "Detailed information about the [RESOURCE]",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.resource_non_study_details.resource_version",
                    "string",
                    "0..1",
                    "yes",
                    "-",
                    "Version of the [RESOURCE]",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.resource_identifier",
                    "string",
                    "1..1",
                    "no",
                    "-",
                    "ID of the [RESOURCE]",
                    "",
                    "",
                    "",
                    "",
                ],
            ],
            columns=[
                "item",
                "data_type",
                "cardinality",
                "display_on_create",
                "allowed_values",
                "display_name",
                "description",
                "additional_information",
                "short_input_help",
                "input_example",
            ],
        )

        schema = JSONSchemaGenerator().from_csv(df)

        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        validator.validate({"resource_identifier": "test", "resource_type": "Study"})
        validator.validate(
            {
                "resource_identifier": "test",
                "resource_type": "Substudy/Data collection event",
            }
        )
        validator.validate(
            {
                "resource_identifier": "test",
                "resource_type": "Dataset",
                "resource_non_study_details": {"resource_version": "1.0"},
            }
        )
        validator.validate(
            {
                "resource_identifier": "test",
                "resource_type": "Dataset",
                "resource_non_study_details": {},
            }
        )
        validator.validate(
            {
                "resource_identifier": "test",
                "resource_type": "Study protocol",
                "resource_non_study_details": {"resource_version": "1.0"},
            }
        )
        validator.validate(
            {
                "resource_identifier": "test",
                "resource_type": "Study protocol",
                "resource_non_study_details": {},
            }
        )
        with self.assertRaises(ValidationError):
            validator.validate(
                {
                    "resource_identifier": "test",
                    "resource_type": "Study",
                    "resource_non_study_details": {"resource_version": "1.0"},
                }
            )
        with self.assertRaises(ValidationError):
            validator.validate(
                {
                    "resource_identifier": "test",
                    "resource_type": "Study",
                    "resource_non_study_details": {},
                }
            )
        with self.assertRaises(ValidationError):
            validator.validate(
                {
                    "resource_identifier": "test",
                    "resource_type": "Substudy/Data collection event",
                    "resource_non_study_details": {"resource_version": "1.0"},
                }
            )
        with self.assertRaises(ValidationError):
            validator.validate(
                {
                    "resource_identifier": "test",
                    "resource_type": "Substudy/Data collection event",
                    "resource_non_study_details": {},
                }
            )
        with self.assertRaises(ValidationError):
            validator.validate(
                {"resource_identifier": "test", "resource_type": "Dataset"}
            )
        with self.assertRaises(ValidationError):
            validator.validate(
                {"resource_identifier": "test", "resource_type": "Study protocol"}
            )

    def test_within_repeatable_backbone_element(self):
        df = pandas.DataFrame(
            [
                [
                    "Resource",
                    "BackboneElement",
                    "1..1",
                    "yes",
                    "-",
                    "Resource",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.roles",
                    "BackboneElement",
                    "1..*",
                    "yes",
                    "-",
                    "Role(s)",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.roles.role_name_type",
                    "CodeableConcept",
                    "1..1",
                    "yes",
                    "Personal\nOrganisational",
                    "Type of the name",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.roles.role_name_organisational_group",
                    "BackboneElement",
                    '1..1, if Resource.roles.role_name_type=="Organisational"; otherwise 0..0',
                    "no",
                    "-",
                    "Details about the organisation/institution/group/etc.",
                    "",
                    "",
                    "",
                    "",
                ],
                [
                    "Resource.roles.role_name_organisational_group.role_name_organisational_group_name",
                    "string",
                    "1..1",
                    "yes",
                    "-",
                    "Name of the organisation/institution/group",
                    "",
                    "",
                    "",
                    "",
                ],
            ],
            columns=[
                "item",
                "data_type",
                "cardinality",
                "display_on_create",
                "allowed_values",
                "display_name",
                "description",
                "additional_information",
                "short_input_help",
                "input_example",
            ],
        )

        schema = JSONSchemaGenerator().from_csv(df)

        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        validator.validate(
            {
                "roles": [
                    {
                        "role_name_type": "Organisational",
                        "role_name_organisational_group": {
                            "role_name_organisational_group_name": "Test Org"
                        },
                    },
                    {"role_name_type": "Personal"},
                ]
            }
        )

    def test_MDS(self):
        assets_dir = os.path.join(os.path.dirname(__file__), "assets")
        mds_file = os.path.join(assets_dir, "MDS_v3_1.json")
        sample_study_file = os.path.join(assets_dir, "sample_study.json")
        sample_non_study_file = os.path.join(assets_dir, "sample_non_study.json")

        with open(mds_file) as f:
            mds = json.load(f)
        with open(sample_study_file) as f:
            sample_study = json.load(f)
        with open(sample_non_study_file) as f:
            sample_non_study = json.load(f)
        df = pandas.DataFrame(
            mds,
            columns=[
                "item",
                "data_type",
                "cardinality",
                "display_on_create",
                "allowed_values",
                "display_name",
                "description",
                "additional_information",
                "short_input_help",
                "input_example",
            ],
        )

        schema = JSONSchemaGenerator().from_csv(df)

        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        validator.validate(sample_study)
        validator.validate(sample_non_study)

    # TODO Add test cases

    @unittest.skip
    def test_x_neq_y(self):
        pass

    @unittest.skip
    def test_x_eq_NULL(self):
        pass

    @unittest.skip
    def test_x_neq_NULL(self):
        pass

    @unittest.skip
    def test_x_eq_y_OR_z_eq_a(self):
        pass

    @unittest.skip
    def test_x_eq_y_AND_z_eq_a(self):
        pass

    @unittest.skip
    def test_0_to_star(self):
        pass

    @unittest.skip
    def test_1_to_star(self):
        pass
