def safe_get_keys(data, keys):
    """Safely traverses a dictionary and returns the list of dict keys; returns None if keys are missing or a value is a boolean/None."""
    for key in keys:
        if isinstance(data, dict):
            data = data.get(key)
        else:
            return None
    if data is None:
        return None
    return list(data.keys())

def postprocess(schema):
    # Remove "identifier" from required fields
    schema["allOf"][0]["required"] = [x for x in schema["allOf"][0]["required"] if x != "identifier"]

    # Add condition that "email" is required for contributors of type "Contact"
    schema["allOf"][0]["properties"]["contributors"]["items"]["allOf"] = [
        {
            "if": {
                "anyOf": [
                    {
                        "properties": {
                            "personal": {
                                "properties": {
                                    "type": {
                                        "const": "Contact"
                                    }
                                },
                                "required": ["type"]
                            }
                        },
                        "required": ["personal"]
                    },
                    {
                        "properties": {
                            "organisational": {
                                "properties": {
                                    "type": {
                                        "const": "Contact"
                                    }
                                },
                                "required": ["type"]
                            }
                        },
                        "required": ["organisational"]
                    }
                ]
            },
            "then": {
                "required": ["email"]
            }
        }
    ]

    # Add condition that at least one "Creator/Author" and at least one "Contact" must be present in contributors
    schema["allOf"][0]["properties"]["contributors"]["allOf"] = [
        {
            "contains": {
                "anyOf": [
                    {
                        "type": "object",
                        "properties": {
                            "personal": {
                                "type": "object",
                                "properties": {
                                    "type": {
                                        "const": "Creator/Author"
                                    }
                                },
                                "required": [
                                    "type"
                                ]
                            }
                        },
                        "required": [
                            "personal"
                        ]
                    },
                    {
                        "type": "object",
                        "properties": {
                            "organisational": {
                                "type": "object",
                                "properties": {
                                    "type": {
                                        "const": "Creator/Author"
                                    }
                                },
                                "required": [
                                    "type"
                                ]
                            }
                        },
                        "required": [
                            "organisational"
                        ]
                    }
                ],
                "errorMessage": "At least one contributor of type \"Creator/Author\" is required"
            }
        },
        {
            "contains": {
                "anyOf": [
                    {
                        "type": "object",
                        "properties": {
                            "personal": {
                                "type": "object",
                                "properties": {
                                    "type": {
                                        "const": "Contact"
                                    }
                                },
                                "required": [
                                    "type"
                                ]
                            }
                        },
                        "required": [
                            "personal"
                        ]
                    },
                    {
                        "type": "object",
                        "properties": {
                            "organisational": {
                                "type": "object",
                                "properties": {
                                    "type": {
                                        "const": "Contact"
                                    }
                                },
                                "required": [
                                    "type"
                                ]
                            }
                        },
                        "required": [
                            "organisational"
                        ]
                    }
                ],
                "errorMessage": "At least one contributor of type \"Contact\" is required"
            }
        }
    ]

    # Add conditions with top-level OR

    # 1. mortalityData: "if (Resource.classification.type == ('Study' OR 'Substudy') AND Design.studyType.nonInterventional == ('Longitudinal' OR 'Cohort' OR 'Case-cohort' OR 'Birth cohort' OR 'Trend' OR 'Panel')) OR Resource.classification.type == ('Registry' OR 'Secondary data source')"

    mortality_data_condition_index = next(
        (i for i, d in enumerate(schema["allOf"])
         if safe_get_keys(d, ["then", "properties", "design", "properties"]) == ["mortalityData"]
         and safe_get_keys(d, ["else", "properties", "design", "properties"]) == ["mortalityData"]),
        None
    )

    if mortality_data_condition_index is not None:
        schema["allOf"][mortality_data_condition_index]["if"] = {
            "anyOf": [
                schema["allOf"][mortality_data_condition_index]["if"],
                {
                    "properties": {
                        "classification": {
                            "properties": {
                                "type": {
                                    "enum": [
                                        "Registry",
                                        "Secondary data source"
                                    ]
                                }
                            },
                            "required": [
                                "type"
                            ]
                        }
                    },
                    "required": [
                        "classification"
                    ]
                }
            ]
        }

    # 2. design.exposures: "if (Resource.classification.type == ('Study' OR 'Substudy') AND Design.primaryDesign == 'Non-interventional') OR Resource.classification.type == ('Registry' OR 'Secondary data source')"

    exposures_condition_index = next(
        (i for i, d in enumerate(schema["allOf"])
         if safe_get_keys(d, ["then", "properties", "design", "properties"]) == ["exposures"]
         and safe_get_keys(d, ["else", "properties", "design", "properties"]) == ["exposures"]),
        None
    )

    if exposures_condition_index is not None:
        schema["allOf"][exposures_condition_index]["if"] = {
            "anyOf": [
                schema["allOf"][exposures_condition_index]["if"],
                {
                    "properties": {
                        "classification": {
                            "properties": {
                                "type": {
                                    "enum": [
                                        "Registry",
                                        "Secondary data source"
                                    ]
                                }
                            },
                            "required": [
                                "type"
                            ]
                        }
                    },
                    "required": [
                        "classification"
                    ]
                }
            ]
        }

    # 3. design.nonInterventional: "(Resource.classification.type == ('Study' OR 'Substudy') AND Design.primaryDesign == 'Non-interventional') OR Resource.classification.type == ('Registry' OR 'Secondary data source')"

    non_interventional_condition_index = next(
        (i for i, d in enumerate(schema["allOf"])
         if safe_get_keys(d, ["then", "properties", "design", "properties"]) == ["nonInterventional"]
         and safe_get_keys(d, ["else", "properties", "design", "properties"]) == ["nonInterventional"]),
        None
    )

    if non_interventional_condition_index is not None:
        schema["allOf"][non_interventional_condition_index]["if"] = {
        "anyOf": [
            {
                "properties": {
                    "classification": {
                        "properties": {
                            "type": {
                                "enum": [
                                    "Study",
                                    "Substudy"
                                ]
                            }
                        },
                        "required": [
                            "type"
                        ]
                    },
                    "design": {
                        "properties": {
                            "primaryDesign": {
                                "enum": [
                                    "Non-interventional"
                                ]
                            }
                        },
                        "required": [
                            "primaryDesign"
                        ]
                    }
                },
                "required": [
                    "design"
                ]
            },
            {
                "properties": {
                    "classification": {
                        "properties": {
                            "type": {
                                "enum": [
                                    "Registry",
                                    "Secondary data source"
                                ]
                            }
                        },
                        "required": [
                            "type"
                        ]
                    }
                },
                "required": [
                    "classification"
                ]
            }
        ]
    }

    return schema