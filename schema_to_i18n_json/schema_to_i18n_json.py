import argparse
import json
import re
import pandas
import os
from typing import Any, Dict, List


ISO_639_1_LANGUAGES = [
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
]


def remove_empty(value: str):
    if str(value).strip() == "-":
        return ""
    return str(value).strip()


def replace_resource(value: str, replace_prefixes: bool):
    return_value = value

    if replace_prefixes:
        return_value = re.sub(
            r"of the \[RESOURCE\]",
            "{{resource_type, add_prefix}}",
            return_value,
            flags=re.IGNORECASE,
        )
        return_value = re.sub(
            r"describing the \[RESOURCE\]",
            "{{resource_type, add_prefix(prefix: 'describing the')}}",
            return_value,
            flags=re.IGNORECASE,
        )
        return_value = re.sub(
            r"about the \[RESOURCE\]",
            "{{resource_type, add_prefix(prefix: 'about the')}}",
            return_value,
            flags=re.IGNORECASE,
        )
        return_value = re.sub(
            r"in the \[RESOURCE\]",
            "{{resource_type, add_prefix(prefix: 'in the')}}",
            return_value,
            flags=re.IGNORECASE,
        )

    return_value = re.sub(
        r"\[RESOURCE\]",
        "{{resource_type, lowercase}}",
        return_value,
        flags=re.IGNORECASE,
    )

    return return_value


def format_for_i18n(value: str, replace_prefixes: bool = False):
    return replace_resource(remove_empty(value), replace_prefixes)


def format_value_set_for_i18n(value: str):
    # TODO do not hardcode these value sets
    if value == "Language names from the ISO 639-1 list":
        return ISO_639_1_LANGUAGES

    return list(map(lambda x: re.sub(r"\s+", " ", x.strip()), value.split("\n")))


def convert_i18n(df):
    items = {}
    for item in df.iterrows():
        prefix = re.sub(r"^Resource", "resource", item[1]["item"])
        prefix = re.sub(r"^Design", "resource.design", prefix)
        prefix = re.sub(
            r"^DietAssessment", "resource.customMetadata.dietAssessment", prefix
        )
        prefix = re.sub(
            r"^ChronicDiseasesEpidemiology",
            "resource.customMetadata.chronicDiseasesEpidemiology",
            prefix,
        )
        prefix = re.sub(
            r"^RecordLinkage", "resource.customMetadata.recordLinkage", prefix
        )

        items[prefix] = format_for_i18n(item[1]["display_name"], replace_prefixes=True)
        items[prefix + "_definition"] = format_for_i18n(item[1]["description"])
        items[prefix + "_additional_information"] = format_for_i18n(
            item[1]["additional_information"]
        )
        items[prefix + "_short_input_help"] = format_for_i18n(
            item[1]["short_input_help"]
        )
        items[prefix + "_type"] = format_for_i18n(item[1]["data_type"])
        items[prefix + "_cardinality"] = format_for_i18n(
            item[1]["cardinality"]
        ).replace("'", '"')
        items[prefix + "_placeholder"] = format_for_i18n(item[1]["input_example"])
        if item[1]["allowed_values"] != "-":
            items[prefix + "_valueset"] = format_value_set_for_i18n(
                item[1]["allowed_values"]
            )
        else:
            if items[prefix + "_type"] == "boolean":
                # default value set for boolean properties
                items[prefix + "_valueset"] = ["Yes", "No"]
            else:
                items[prefix + "_valueset"] = item[1]["allowed_values"]
    return items


def extract_json_schema_properties(
    schema: Any,
    records: List[Dict[str, Any]],
    item_path: str = "Resource",
    keys_to_extract: List[str] = [],
) -> None:
    """Recursively traverse the JSON Schema and extract values for keys_to_extract."""
    extracted_values = {key: schema.get(key, "") for key in keys_to_extract}
    if extracted_values["allowed_values"] == "":
        extracted_values["allowed_values"] = "-"

    if any(value is not None for value in extracted_values.values()):
        extracted_values["item"] = item_path
        records.append(extracted_values)

    # if children exist, go deeper
    if schema["type"] == "object":
        for key, value in schema["properties"].items():
            extract_json_schema_properties(
                value, records, f"{item_path}.{key}", keys_to_extract
            )
    if schema["type"] == "array" and schema["items"]["type"] == "object":
        for key, value in schema["items"]["properties"].items():
            extract_json_schema_properties(
                value, records, f"{item_path}.{key}", keys_to_extract
            )


def main():
    parser = argparse.ArgumentParser(
        description="Converts metadata schema CSV/JSON to i18n JSON file."
    )
    parser.add_argument("schema_file", help="path to CSV/JSON schema definition")
    args = parser.parse_args()

    schema_name, schema_type = os.path.splitext(os.path.basename(args.schema_file))
    assert schema_type in [".csv", ".json"], "schema_file must be '.csv' or '.json'"

    if schema_type == ".csv":
        df = pandas.read_csv(args.schema_file, sep=";")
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

    elif schema_type == ".json":
        with open(args.schema_file, "r", encoding="utf-8") as file:
            schema = json.load(file)
        keys_to_extract = [
            "display_name",
            "description",
            "additional_information",
            "short_input_help",
            "data_type",
            "cardinality",
            "input_example",
            "allowed_values",
        ]
        records = []
        extract_json_schema_properties(schema, records, keys_to_extract=keys_to_extract)
        df = pandas.DataFrame(records)

    out_file_name = schema_name + "_i18n.json"

    with open(out_file_name, "w", encoding="utf-8") as f:
        json.dump(convert_i18n(df), f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    main()
