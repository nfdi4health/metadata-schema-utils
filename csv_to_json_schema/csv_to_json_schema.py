import argparse
import json
import os

import pandas
import sys
import re

JSON_SCHEMA_VERSION = "https://json-schema.org/draft/2020-12/schema"


class EntityUnknownError(Exception):
    def __init__(self, entity_name):
        super().__init__('Unknown entity: "%s"' % entity_name)


class EntityHasWrongTypeError(Exception):
    def __init__(self, entity_name):
        super().__init__('Parent entity "%s" is neither array nor object' % entity_name)


class UnsupportedConditionOpError(Exception):
    def __init__(self, prop_name, op):
        super().__init__(
            'Unsupported operand found in conditional cardinality of property "%s": "%s"'
            % (prop_name, op)
        )


class UnsupportedCardinalityError(Exception):
    def __init__(self, cardinality):
        super().__init__(
            'BackboneElement with cardinality "%s" not implemented' % cardinality
        )


def init_schema():
    return {
        "$schema": JSON_SCHEMA_VERSION,
        "type": "object",
        "properties": {},
        "additionalProperties": False,
        "required": [],
        "$defs": {
            "Country_names_from_the_ISO_3166-1_list": {
                "type": "string",
                "enum": [
                    "Andorra",
                    "United Arab Emirates (the)",
                    "Afghanistan",
                    "Antigua and Barbuda",
                    "Anguilla",
                    "Albania",
                    "Armenia",
                    "Angola",
                    "Antarctica",
                    "Argentina",
                    "American Samoa",
                    "Austria",
                    "Australia",
                    "Aruba",
                    "Åland Islands",
                    "Azerbaijan",
                    "Bosnia and Herzegovina",
                    "Barbados",
                    "Bangladesh",
                    "Belgium",
                    "Burkina Faso",
                    "Bulgaria",
                    "Bahrain",
                    "Burundi",
                    "Benin",
                    "Saint Barthélemy",
                    "Bermuda",
                    "Brunei Darussalam",
                    "Bolivia (Plurinational State of)",
                    "Bonaire, Sint Eustatius and Saba",
                    "Brazil",
                    "Bahamas (The)",
                    "Bhutan",
                    "Bouvet Island",
                    "Botswana",
                    "Belarus",
                    "Belize",
                    "Canada",
                    "Cocos (Keeling) Islands (the)",
                    "Congo (the Democratic Republic of the)",
                    "Central African Republic (the)",
                    "Congo (the)",
                    "Switzerland",
                    "Côte d'Ivoire",
                    "Cook Islands (the)",
                    "Chile",
                    "Cameroon",
                    "China",
                    "Colombia",
                    "Costa Rica",
                    "Cuba",
                    "Cabo Verde",
                    "Curaçao",
                    "Christmas Island",
                    "Cyprus",
                    "Czechia",
                    "Germany",
                    "Djibouti",
                    "Denmark",
                    "Dominica",
                    "Dominican Republic (the)",
                    "Algeria",
                    "Ecuador",
                    "Estonia",
                    "Egypt",
                    "Western Sahara*",
                    "Eritrea",
                    "Spain",
                    "Ethiopia",
                    "Finland",
                    "Fiji",
                    "Falkland Islands (the) [Malvinas]",
                    "Micronesia (Federated States of)",
                    "Faroe Islands (the)",
                    "France",
                    "Gabon",
                    "United Kingdom of Great Britain and Northern Ireland (the)",
                    "Grenada",
                    "Georgia",
                    "French Guiana",
                    "Guernsey",
                    "Ghana",
                    "Gibraltar",
                    "Greenland",
                    "Gambia (the)",
                    "Guinea",
                    "Guadeloupe",
                    "Equatorial Guinea",
                    "Greece",
                    "South Georgia and the South Sandwich Islands",
                    "Guatemala",
                    "Guam",
                    "Guinea-Bissau",
                    "Guyana",
                    "Hong Kong",
                    "Heard Island and McDonald Islands",
                    "Honduras",
                    "Croatia",
                    "Haiti",
                    "Hungary",
                    "Indonesia",
                    "Ireland",
                    "Israel",
                    "Isle of Man",
                    "India",
                    "British Indian Ocean Territory (the)",
                    "Iraq",
                    "Iran (Islamic Republic of)",
                    "Iceland",
                    "Italy",
                    "Jersey",
                    "Jamaica",
                    "Jordan",
                    "Japan",
                    "Kenya",
                    "Kyrgyzstan",
                    "Cambodia",
                    "Kiribati",
                    "Comoros (the)",
                    "Saint Kitts and Nevis",
                    "Korea (the Democratic People's Republic of)",
                    "Korea (the Republic of)",
                    "Kuwait",
                    "Cayman Islands (the)",
                    "Kazakhstan",
                    "Lao People's Democratic Republic (the)",
                    "Lebanon",
                    "Saint Lucia",
                    "Liechtenstein",
                    "Sri Lanka",
                    "Liberia",
                    "Lesotho",
                    "Lithuania",
                    "Luxembourg",
                    "Latvia",
                    "Libya",
                    "Morocco",
                    "Monaco",
                    "Moldova (the Republic of)",
                    "Montenegro",
                    "Saint Martin (French part)",
                    "Madagascar",
                    "Marshall Islands (the)",
                    "North Macedonia",
                    "Mali",
                    "Myanmar",
                    "Mongolia",
                    "Macao",
                    "Northern Mariana Islands (the)",
                    "Martinique",
                    "Mauritania",
                    "Montserrat",
                    "Malta",
                    "Mauritius",
                    "Maldives",
                    "Malawi",
                    "Mexico",
                    "Malaysia",
                    "Mozambique",
                    "Namibia",
                    "New Caledonia",
                    "Niger (the)",
                    "Norfolk Island",
                    "Nigeria",
                    "Nicaragua",
                    "Netherlands (Kingdom of the)",
                    "Norway",
                    "Nepal",
                    "Nauru",
                    "Niue",
                    "New Zealand",
                    "Oman",
                    "Panama",
                    "Peru",
                    "French Polynesia",
                    "Papua New Guinea",
                    "Philippines (the)",
                    "Pakistan",
                    "Poland",
                    "Saint Pierre and Miquelon",
                    "Pitcairn",
                    "Puerto Rico",
                    "Palestine, State of",
                    "Portugal",
                    "Palau",
                    "Paraguay",
                    "Qatar",
                    "Réunion",
                    "Romania",
                    "Serbia",
                    "Russian Federation (the)",
                    "Rwanda",
                    "Saudi Arabia",
                    "Solomon Islands",
                    "Seychelles",
                    "Sudan (the)",
                    "Sweden",
                    "Singapore",
                    "Saint Helena, Ascension and Tristan da Cunha",
                    "Slovenia",
                    "Svalbard and Jan Mayen",
                    "Slovakia",
                    "Sierra Leone",
                    "San Marino",
                    "Senegal",
                    "Somalia",
                    "Suriname",
                    "South Sudan",
                    "Sao Tome and Principe",
                    "El Salvador",
                    "Sint Maarten (Dutch part)",
                    "Syrian Arab Republic (the)",
                    "Eswatini",
                    "Turks and Caicos Islands (the)",
                    "Chad",
                    "French Southern Territories (the)",
                    "Togo",
                    "Thailand",
                    "Tajikistan",
                    "Tokelau",
                    "Timor-Leste",
                    "Turkmenistan",
                    "Tunisia",
                    "Tonga",
                    "Türkiye",
                    "Trinidad and Tobago",
                    "Tuvalu",
                    "Taiwan (Province of China)",
                    "Tanzania, the United Republic of",
                    "Ukraine",
                    "Uganda",
                    "United States Minor Outlying Islands (the)",
                    "United States of America (the)",
                    "Uruguay",
                    "Uzbekistan",
                    "Holy See (the)",
                    "Saint Vincent and the Grenadines",
                    "Venezuela (Bolivarian Republic of)",
                    "Virgin Islands (British)",
                    "Virgin Islands (U.S.)",
                    "Viet Nam",
                    "Vanuatu",
                    "Wallis and Futuna",
                    "Samoa",
                    "Yemen",
                    "Mayotte",
                    "South Africa",
                    "Zambia",
                    "Zimbabwe",
                ],
            },
            "Language_names_from_the_ISO_639-1_list": {
                "type": "string",
                "enum": [
                    "AA (Afar)",
                    "AB (Abkhaz)",
                    "AE (Avestan)",
                    "AF (Afrikaans)",
                    "AK (Akan)",
                    "AM (Amharic)",
                    "AN (Aragonese)",
                    "AR (Arabic)",
                    "AS (Assamese)",
                    "AV (Avaric)",
                    "AY (Aymara)",
                    "AZ (Azerbaijani)",
                    "BA (Bashkir)",
                    "BE (Belarusian)",
                    "BG (Bulgarian)",
                    "BI (Bislama)",
                    "BM (Bambara)",
                    "BN (Bengali)",
                    "BO (Tibetan)",
                    "BR (Breton)",
                    "BS (Bosnian)",
                    "CA (Catalan)",
                    "CE (Chechen)",
                    "CH (Chamorro)",
                    "CO (Corsican)",
                    "CR (Cree)",
                    "CS (Czech)",
                    "CU (Old Church Slavonic)",
                    "CV (Chuvash)",
                    "CY (Welsh)",
                    "DA (Danish)",
                    "DE (German)",
                    "DV (Divehi)",
                    "DZ (Dzongkha)",
                    "EE (Ewe)",
                    "EL (Greek)",
                    "EN (English)",
                    "EO (Esperanto)",
                    "ES (Spanish)",
                    "ET (Estonian)",
                    "EU (Basque)",
                    "FA (Persian)",
                    "FF (Fula)",
                    "FI (Finnish)",
                    "FJ (Fijian)",
                    "FO (Faroese)",
                    "FR (French)",
                    "FY (Western Frisian)",
                    "GA (Irish)",
                    "GD (Scottish Gaelic)",
                    "GL (Galician)",
                    "GN (Guaraní)",
                    "GU (Gujarati)",
                    "GV (Manx)",
                    "HA (Hausa)",
                    "HE (Hebrew)",
                    "HI (Hindi)",
                    "HO (Hiri Motu)",
                    "HR (Croatian)",
                    "HT (Haitian)",
                    "HU (Hungarian)",
                    "HY (Armenian)",
                    "HZ (Herero)",
                    "IA (Interlingua)",
                    "ID (Indonesian)",
                    "IE (Interlingue)",
                    "IG (Igbo)",
                    "II (Nuosu)",
                    "IK (Inupiaq)",
                    "IO (Ido)",
                    "IS (Icelandic)",
                    "IT (Italian)",
                    "IU (Inuktitut)",
                    "JA (Japanese)",
                    "JV (Javanese)",
                    "KA (Georgian)",
                    "KG (Kongo)",
                    "KI (Kikuyu)",
                    "KJ (Kwanyama)",
                    "KK (Kazakh)",
                    "KL (Kalaallisut)",
                    "KM (Khmer)",
                    "KN (Kannada)",
                    "KO (Korean)",
                    "KR (Kanuri)",
                    "KS (Kashmiri)",
                    "KU (Kurdish)",
                    "KV (Komi)",
                    "KW (Cornish)",
                    "KY (Kyrgyz)",
                    "LA (Latin)",
                    "LB (Luxembourgish)",
                    "LG (Ganda)",
                    "LI (Limburgish)",
                    "LN (Lingala)",
                    "LO (Lao)",
                    "LT (Lithuanian)",
                    "LU (Luba-Katanga)",
                    "LV (Latvian)",
                    "MG (Malagasy)",
                    "MH (Marshallese)",
                    "MI (Māori)",
                    "MK (Macedonian)",
                    "ML (Malayalam)",
                    "MN (Mongolian)",
                    "MR (Marathi)",
                    "MS (Malay)",
                    "MT (Maltese)",
                    "MY (Burmese)",
                    "NA (Nauru)",
                    "NB (Norwegian Bokmål)",
                    "ND (Northern Ndebele)",
                    "NE (Nepali)",
                    "NG (Ndonga)",
                    "NL (Dutch)",
                    "NN (Norwegian Nynorsk)",
                    "NO (Norwegian)",
                    "NR (Southern Ndebele)",
                    "NV (Navajo)",
                    "NY (Chichewa)",
                    "OC (Occitan)",
                    "OJ (Ojibwe)",
                    "OM (Oromo)",
                    "OR (Oriya)",
                    "OS (Ossetian)",
                    "PA (Panjabi)",
                    "PI (Pāli)",
                    "PL (Polish)",
                    "PS (Pashto)",
                    "PT (Portuguese)",
                    "QU (Quechua)",
                    "RM (Romansh)",
                    "RN (Kirundi)",
                    "RO (Romanian)",
                    "RU (Russian)",
                    "RW (Kinyarwanda)",
                    "SA (Sanskrit)",
                    "SC (Sardinian)",
                    "SD (Sindhi)",
                    "SE (Northern Sami)",
                    "SG (Sango)",
                    "SI (Sinhala)",
                    "SK (Slovak)",
                    "SL (Slovenian)",
                    "SM (Samoan)",
                    "SN (Shona)",
                    "SO (Somali)",
                    "SQ (Albanian)",
                    "SR (Serbian)",
                    "SS (Swati)",
                    "ST (Southern Sotho)",
                    "SU (Sundanese)",
                    "SV (Swedish)",
                    "SW (Swahili)",
                    "TA (Tamil)",
                    "TE (Telugu)",
                    "TG (Tajik)",
                    "TH (Thai)",
                    "TI (Tigrinya)",
                    "TK (Turkmen)",
                    "TL (Tagalog)",
                    "TN (Tswana)",
                    "TO (Tonga)",
                    "TR (Turkish)",
                    "TS (Tsonga)",
                    "TT (Tatar)",
                    "TW (Twi)",
                    "TY (Tahitian)",
                    "UG (Uyghur)",
                    "UK (Ukrainian)",
                    "UR (Urdu)",
                    "UZ (Uzbek)",
                    "VE (Venda)",
                    "VI (Vietnamese)",
                    "VO (Volapük)",
                    "WA (Walloon)",
                    "WO (Wolof)",
                    "XH (Xhosa)",
                    "YI (Yiddish)",
                    "YO (Yoruba)",
                    "ZA (Zhuang)",
                    "ZH (Chinese)",
                    "ZU (Zulu)",
                ],
            },
        },
    }


def print_error_message(row_number, row_name, message):
    sys.stderr.write("ERROR: Skipping row %d" % row_number)
    if row_name:
        sys.stderr.write(' ("%s")' % row_name)
    sys.stderr.write(": %s\n" % message)


class JSONSchemaGenerator:
    def __init__(self):
        self.props = {}
        self.schema = init_schema()
        self.conditions = []

    def _get_prop(self, entity_name):
        try:
            return self.props[entity_name]
        except KeyError:
            raise EntityUnknownError(entity_name)

    def _add_prop(
        self, prop_entity_name, prop_entity, prop_name_relative, prop, required
    ):
        def _get_prop_type(prop):
            entity_items_type = None
            entity_type = prop["type"]
            if entity_type == "array":
                entity_items_type = prop["items"]["type"]
            return entity_type, entity_items_type

        if prop_entity:
            entity_type, entity_items_type = _get_prop_type(prop_entity)

            if entity_type not in ["array", "object"] or (
                entity_items_type and entity_items_type != "object"
            ):
                raise EntityHasWrongTypeError(prop_entity_name)

            elif entity_type == "array":
                prop_entity["items"]["properties"][prop_name_relative] = prop

                if required:
                    prop_entity["items"]["required"].append(prop_name_relative)

            elif entity_type == "object":
                prop_entity["properties"][prop_name_relative] = prop

                if required:
                    prop_entity["required"].append(prop_name_relative)

        else:
            # add to top level if no parent entity
            self.schema["properties"][prop_name_relative] = prop
            if required:
                self.schema["required"].append(prop_name_relative)

    def _parse_conditions_from_cardinality(self, cardinality, prop_name, prop):

        def _create_subschema(
            prop_name, properties, required=False, for_if_condition=False, invert=False
        ):
            current_prop_name = prop_name
            path = properties
            current_prop_is_innermost = True

            while True:
                if not current_prop_name:
                    break

                current_prop = self._get_prop(current_prop_name)
                current_prop_name_relative = current_prop_name.split(".")[-1]
                if (
                    current_prop["type"] == "array"
                    and type(path) is not bool
                    and "type" not in path
                ):
                    if for_if_condition:
                        path = {
                            "properties": {
                                current_prop_name_relative: {
                                    "type": "array",
                                    "contains": path,
                                }
                            }
                        }
                    else:
                        path = {
                            "properties": {
                                current_prop_name_relative: {
                                    "type": "array",
                                    "items": path,
                                }
                            }
                        }
                else:
                    path = {"properties": {current_prop_name_relative: path}}

                if required and (for_if_condition or current_prop_is_innermost):
                    # for if conditions, every level is required (the condition should not match if the property isn't
                    # present)
                    # for then and else, only mark innermost prop as required
                    path["required"] = [current_prop_name_relative]

                current_prop_name = ".".join(current_prop_name.split(".")[:-1])
                current_prop_is_innermost = False

            if invert:
                path = {"not": path}

            return path

        def _create_condition(if_cond, schema_then, schema_else):
            if_cond_it, schema_then_it, schema_else_it = (
                if_cond,
                schema_then,
                schema_else,
            )
            (
                search_innermost_array_prop,
                innermost_array_prop,
                path_to_innermost_array_prop,
            ) = True, None, []
            if_inverted = False

            if (
                "not" in if_cond_it
                and "properties" in if_cond_it["not"]
                and len(if_cond_it["not"]["properties"].keys()) > 0
            ):
                if (
                    "properties" in if_cond_it
                    and len(if_cond_it["properties"].keys()) > 0
                ):
                    search_innermost_array_prop = False
                else:
                    if_cond_it = if_cond_it["not"]
                    if_inverted = True

            # Walk through all three (if, then, else) simultaneously to find innermost shared array prop (if one exists)
            while search_innermost_array_prop:
                if_properties, then_properties, else_properties = None, None, None
                if (
                    "properties" in if_cond_it
                    and len(if_cond_it["properties"].keys()) > 0
                ):
                    if_properties = if_cond_it["properties"]
                if (
                    "properties" in schema_then_it
                    and len(schema_then_it["properties"].keys()) > 0
                ):
                    then_properties = schema_then_it["properties"]
                if (
                    "properties" in schema_else_it
                    and len(schema_else_it["properties"].keys()) > 0
                ):
                    else_properties = schema_else_it["properties"]
                if not (if_properties and then_properties and else_properties):
                    break
                top_level_prop_if_cond = list(if_properties.keys())[0]
                top_level_prop_then = list(then_properties.keys())[0]
                top_level_prop_else = list(else_properties.keys())[0]

                # If prop is shared...
                if (
                    top_level_prop_if_cond == top_level_prop_then
                    and top_level_prop_then == top_level_prop_else
                ):
                    # ...go down one layer
                    if_cond_it = if_properties[top_level_prop_if_cond]
                    schema_then_it = then_properties[top_level_prop_if_cond]
                    schema_else_it = else_properties[top_level_prop_if_cond]
                    path_to_innermost_array_prop.extend(
                        ["properties", top_level_prop_then]
                    )

                    # Check if it is an array prop...
                    if "type" in if_cond_it:
                        top_level_prop_type = if_cond_it["type"]
                    else:
                        top_level_prop_type = None

                    if top_level_prop_type == "array":
                        # ...if yes, remember it
                        innermost_array_prop = top_level_prop_if_cond
                        if_cond_it = if_cond_it["contains"]
                        schema_then_it = schema_then_it["items"]
                        schema_else_it = schema_else_it["items"]
                        path_to_innermost_array_prop.append("items")
                else:
                    break

            if not innermost_array_prop:
                # Reset
                if_cond_it, schema_then_it, schema_else_it = (
                    if_cond,
                    schema_then,
                    schema_else,
                )
                if_inverted = False

            if not if_inverted:
                cond = {
                    "if": if_cond_it,
                    "then": schema_then_it,
                    "else": schema_else_it,
                }
            else:
                cond = {
                    "if": {"not": if_cond_it},
                    "then": schema_then_it,
                    "else": schema_else_it,
                }

            if not innermost_array_prop:
                return cond
            else:
                # Recreate path to innermost array prop...
                result = {}
                current = result
                for key in path_to_innermost_array_prop:
                    current[key] = {}
                    current = current[key]
                    if key == innermost_array_prop:
                        break
                current["type"] = "array"
                # ...and insert if-then-else condition at the innermost array prop
                current["items"] = cond
                return result

        def _merge_dicts(dict1, dict2):
            # Source: https://stackoverflow.com/a/24837438
            if not isinstance(dict1, dict) or not isinstance(dict2, dict):
                return dict2
            for k in dict2:
                if k in dict1:
                    dict1[k] = _merge_dicts(dict1[k], dict2[k])
                else:
                    dict1[k] = dict2[k]
            return dict1

        cardinality_conditional = re.match(
            r"""^(?P<card_from>0|1)\.\.(?P<card_to>\d+|\*), \s*
                if \s+ (?P<paren>\()? (?P<cond>\S+ (?:\s+ \S+)*) (?(paren)\)|) \s*; \s*
                otherwise (?:,?) \s+ 0\.\. \s* (?P<otherwise_to>\d+)$""",
            cardinality,
            re.X,
        )

        # TODO correctly parse conditionals with top-level OR
        # e.g. 0..1, if (Resource.classification.type == (\"Study\" OR \"Substudy/Data collection event\") AND Resource.resourceDesign.primaryDesign == \"Non-interventional\") OR Resource.classification.type == (\"Registry\" OR \"Secondary data source\"); otherwise 0..0

        if not cardinality_conditional:
            return None

        cardinality_from = int(cardinality_conditional.group("card_from"))
        otherwise_to = int(cardinality_conditional.group("otherwise_to"))
        and_terms = cardinality_conditional.group("cond").split(" AND ")
        if_cond = {"properties": {}, "not": {}}

        for term in and_terms:
            conds = re.finditer(
                r"""(?:^|\s+ OR \s+) (?P<lhs>\w+(?:\.\w+)*)\s* (?P<op>==|!=) \s*
                                    (?P<paren>\()?
                                        (?P<rhs>(?:\"[^\"]+\"|Null|true|false) (?:\s+ OR \s+ \"[^\"]+\")*)
                                    (?(paren)\)|)""",
                term,
                flags=re.X,
            )
            for cond in conds:
                cond_field_lhs = cond.group("lhs")
                cond_field_op = cond.group("op")
                cond_fields_rhs = list(
                    map(lambda x: x.replace('"', ""), cond.group("rhs").split(" OR "))
                )

                if cond_fields_rhs == ["Null"]:
                    if_cond_props = False
                else:
                    if (
                        cond_fields_rhs in [["Yes"], ["No"], ["true"], ["false"]]
                    ) and self._get_prop(cond_field_lhs)["type"] == "boolean":
                        if cond_fields_rhs in [["Yes"], ["true"]]:
                            cond_fields_rhs = [True]
                        else:
                            cond_fields_rhs = [False]
                    if_cond_props = {"enum": cond_fields_rhs}

                if_cond = _merge_dicts(
                    if_cond,
                    _create_subschema(
                        cond_field_lhs,
                        if_cond_props,
                        # mark property as required if the condition says the property should match an enum
                        # (if we did not do this, the condition would also match if the property is not present)
                        required=type(if_cond_props) is dict
                        and "enum" in if_cond_props,
                        for_if_condition=True,
                        invert=(cond_field_op == "!="),
                    ),
                )

        if (
            otherwise_to == 0
            and len(if_cond["properties"].keys()) > 0
            or len(if_cond["not"].keys()) > 0
        ):
            # Property itself is conditional
            schema_then = _create_subschema(prop_name, prop, cardinality_from == 1)
            schema_else = _create_subschema(prop_name, False)
            self.conditions.append(_create_condition(if_cond, schema_then, schema_else))
            return True
        elif otherwise_to > 0:
            # Property itself isn't conditional, but its required status is
            schema_then = {"properties": {}}
            schema_then_temp = schema_then
            for i, x in enumerate(prop_name.split(".")):
                schema_then_temp["properties"][x] = {"properties": {}}
                if i < (len(prop_name.split(".")) - 1):
                    schema_then_temp = schema_then_temp["properties"][x]
                else:
                    del schema_then_temp["properties"]
                    schema_then_temp["required"] = [x]
            self.conditions.append(_create_condition(if_cond, schema_then, {}))
            return False

    def from_csv(self, df, parse_conditions=True):
        def _get_prop_entity_name(row_values):
            if (
                row_values["data_type"] == "BackboneElement"
                and "." not in row_values["item"]
            ):
                return None
            return ".".join(row_values["item"].split(".")[:-1])

        def _get_prop_name(row_values):
            return row_values["item"]

        def _build_prop_schema(row_values, required, cardinality_multiple):
            schema = {
                "title": row_values["display_name"],
                "description": row_values["description"],
                **(
                    {"example": row_values["input_example"]}
                    if row_values["input_example"] != ""
                    else {}
                ),
                **(
                    {"input_help": row_values["short_input_help"]}
                    if row_values["short_input_help"] != ""
                    else {}
                ),
            }

            if row_values["data_type"] == "BackboneElement":
                if cardinality_multiple:
                    schema["type"] = "array"
                    schema["minItems"] = max(1, int(cardinality_multiple.group(1)))
                    if cardinality_multiple.group(2) != "*":
                        schema["maxItems"] = int(cardinality_multiple.group(2))
                    schema["items"] = {
                        "type": "object",
                        "properties": {},
                        "additionalProperties": False,
                        "required": [],
                    }
                elif re.match("^(0|1)..1", row_values["cardinality"]):
                    schema["type"] = "object"
                    schema["properties"] = {}
                    schema["additionalProperties"] = False
                    schema["required"] = []
                else:
                    raise UnsupportedCardinalityError(row_values["cardinality"])

            elif row_values["data_type"] in [
                "CodeableConcept",
                "integer",
                "decimal",
                "boolean",
                "string",
                "uri",
                "url",
                "date",
            ]:
                subschema = {}

                if row_values["data_type"] == "CodeableConcept":
                    if (
                        row_values["allowed_values"].replace(" ", "_")
                        in self.schema["$defs"].keys()
                    ):
                        subschema["$ref"] = "#/$defs/" + row_values[
                            "allowed_values"
                        ].replace(" ", "_")
                    else:
                        subschema["type"] = "string"
                        allowed_values = row_values["allowed_values"].split("\n")
                        if len(allowed_values) > 1:
                            subschema["enum"] = list(
                                map(
                                    lambda x: re.sub(r"\s+", " ", x.strip()),
                                    allowed_values,
                                )
                            )
                elif row_values["data_type"] == "integer":
                    subschema["type"] = "integer"
                elif row_values["data_type"] == "decimal":
                    subschema["type"] = "number"
                elif row_values["data_type"] == "boolean":
                    subschema["type"] = "boolean"
                elif row_values["data_type"] == "string":
                    subschema["type"] = "string"
                elif row_values["data_type"] in ["uri", "url"]:
                    subschema["type"] = "string"
                    subschema["format"] = "uri"
                elif row_values["data_type"] == "date":
                    subschema["type"] = "string"
                    subschema["format"] = "date-time"

                if required and "type" in subschema and subschema["type"] == "string":
                    subschema["minLength"] = 1

                if cardinality_multiple:
                    schema["type"] = "array"
                    schema["minItems"] = int(cardinality_multiple.group(1))
                    if cardinality_multiple.group(2) != "*":
                        schema["maxItems"] = int(cardinality_multiple.group(2))
                    schema["items"] = subschema
                else:
                    schema.update(subschema)

            return schema

        # Some rows may fail to be processed the first time, because they reference properties in their conditional
        # cardinality that have not been processed yet. We want to keep track of those rows to retry them once at the
        # end
        failed_rows = dict()

        row_number = 0

        while row_number < len(df):
            row_values = df.iloc[row_number]
            row_values = row_values.astype(str).str.strip()

            if row_values["data_type"] not in [
                "BackboneElement",
                "CodeableConcept",
                "integer",
                "decimal",
                "boolean",
                "string",
                "uri",
                "url",
                "date",
            ]:
                print_error_message(
                    row_number, None, 'Unhandled type "%s"' % row_values["data_type"]
                )
                continue

            prop_entity_name = _get_prop_entity_name(row_values)
            prop_name = _get_prop_name(row_values)
            if prop_entity_name:
                try:
                    prop_entity = self._get_prop(prop_entity_name)
                except EntityUnknownError as e:
                    print_error_message(row_number, prop_name, e)
                    row_number += 1
                    continue
            else:
                prop_entity = None

            required = False
            if row_values["cardinality"].startswith("1..") and not re.match(
                r"^1..(\d+|\*),\s*if\s+\S+(\s+\S+)*\s*;\s*otherwise(,?)\s+0\.\.\s*\d+$",
                row_values["cardinality"],
            ):
                required = True

            cardinality_multiple = re.match(
                r"^(\d+)\.\.([2-9]|[1-9]\d+|\*)", row_values["cardinality"]
            )

            try:
                prop_schema = _build_prop_schema(
                    row_values, required, cardinality_multiple
                )
            except UnsupportedCardinalityError as e:
                print_error_message(row_number, prop_name, e)
                row_number += 1
                continue

            self.props[prop_name] = prop_schema

            try:
                if parse_conditions:
                    cond_added = self._parse_conditions_from_cardinality(
                        row_values["cardinality"], prop_name, prop_schema
                    )
                    if cond_added:
                        prop_schema = True

                self._add_prop(
                    prop_entity_name,
                    prop_entity,
                    prop_name.split(".")[-1],
                    prop_schema,
                    required,
                )
            except (
                EntityUnknownError,
                EntityHasWrongTypeError,
                UnsupportedConditionOpError,
            ) as e:
                if prop_name not in failed_rows:
                    # Add again to be retried after all other rows have been processed
                    df = pandas.concat(
                        [df, pandas.DataFrame([row_values])], ignore_index=True
                    )
                    failed_rows[prop_name] = row_number
                else:
                    # Row fails again during retry
                    print_error_message(failed_rows[prop_name], prop_name, e)

            row_number += 1

        # If there is only a single property at the top level, collapse it
        if len(self.schema["properties"].keys()) == 1:
            single_top_level_prop_name = list(self.schema["properties"].keys())[0]
            single_top_level_prop = self.schema["properties"][
                single_top_level_prop_name
            ]
            self.schema = {key: init_schema()[key] for key in ["$schema", "$defs"]}
            self.schema.update(single_top_level_prop)

            for i, cond in enumerate(self.conditions):
                for key in ["if", "then", "else"]:
                    not_temp = None
                    if key in cond:
                        if "not" in cond[key]:
                            not_temp = cond[key]["not"]

                        if (
                            "properties" in cond[key]
                            and single_top_level_prop_name in cond[key]["properties"]
                        ):
                            cond[key] = cond[key]["properties"][
                                single_top_level_prop_name
                            ]

                        if (
                            not_temp
                            and single_top_level_prop_name in not_temp["properties"]
                        ):
                            cond[key]["not"] = not_temp["properties"][
                                single_top_level_prop_name
                            ]
                    else:
                        self.conditions[i] = cond["properties"][
                            single_top_level_prop_name
                        ]
                        break

        # If there are conditional subschemas, add them to "allOf"
        if len(self.conditions) > 0:
            keys = list(self.schema.keys())
            self.schema["allOf"] = [{}]
            for key in keys:
                if key.startswith("$"):
                    continue
                self.schema["allOf"][0][key] = self.schema[key]
                del self.schema[key]
            self.schema["allOf"].extend(self.conditions)

        return self.schema


def main():
    parser = argparse.ArgumentParser(
        description="Converts metadata schema CSV to JSON Schema file."
    )
    parser.add_argument("csv_file", help="path to CSV file")
    parser.add_argument(
        "-c",
        "--no-conditions",
        dest="parse_conditions",
        action="store_false",
        help="don't parse conditions from cardinalities",
    )
    parser.add_argument(
        "-p",
        "--postprocess",
        dest="postprocess",
        help="path to custom python script for postprocessing",
    )
    args = parser.parse_args()

    df = pandas.read_csv(args.csv_file, sep=";")
    df = df[
        [
            "Item",
            "Data Type",
            "Cardinality",
            "Allowed Values",
            "Data element heading || Short name to display (display_name)",
            "Data element description (description)",
            "Data element additional information - general information (additional_information)",
            "Data element additional information - short input help (short_input_help)",
            "Data element additional information - input example (input_example)",
        ]
    ]
    df.columns = [
        "item",
        "data_type",
        "cardinality",
        "allowed_values",
        "display_name",
        "description",
        "additional_information",
        "short_input_help",
        "input_example",
    ]
    df.fillna("", inplace=True)
    cols = [c for c in df.columns if c not in ["allowed_values"]]
    df[cols] = df[cols].replace(r"\s+", " ", regex=True)

    # Rename properties so that Design block is child of Resource
    columns_containing_prop_names = ["item", "cardinality"]
    df[columns_containing_prop_names] = df[columns_containing_prop_names].replace(
        {
            r"^Design": "Resource.design",
            r"\sDesign": " Resource.design",
            r"\(Design": "(Resource.design",
        },
        regex=True,
    )

    # Replace single quotes by double quotes within conditional cardinalities
    df["cardinality"] = df["cardinality"].replace(r"'", '"', regex=True)

    out_file_name = os.path.splitext(os.path.basename(args.csv_file))[0] + ".json"
    schema = JSONSchemaGenerator().from_csv(df, args.parse_conditions)

    if args.postprocess:
        from importlib.machinery import SourceFileLoader

        postprocess_module = SourceFileLoader(
            "postprocess", args.postprocess
        ).load_module()
        schema = postprocess_module.postprocess(schema)

    with open(out_file_name, "w", encoding="utf-8") as f:
        json.dump(schema, f, indent=4, ensure_ascii=False)


if __name__ == "__main__":
    main()
