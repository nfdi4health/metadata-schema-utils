import argparse
import json
import re
from pathlib import Path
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


def format_value_set_for_i18n(value: Any):
    if isinstance(value, list):
        if value == ["Language names from the ISO 639-1 list"]:
            return ISO_639_1_LANGUAGES
        return [re.sub(r"\s+", " ", str(item).strip()) for item in value]
    # TODO do not hardcode these value sets
    if value == "Language names from the ISO 639-1 list":
        return ISO_639_1_LANGUAGES

    return list(map(lambda x: re.sub(r"\s+", " ", x.strip()), value.split("\n")))


def convert_i18n(records):
    items = {}
    for row in records:
        prefix = re.sub(r"^Resource", "resource", row["item"])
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

        items[prefix] = format_for_i18n(row["display_name"], replace_prefixes=True)
        items[prefix + "_definition"] = format_for_i18n(row["description"])
        items[prefix + "_additional_information"] = format_for_i18n(
            row["additional_information"]
        )
        items[prefix + "_short_input_help"] = format_for_i18n(
            row["short_input_help"]
        )
        items[prefix + "_type"] = format_for_i18n(row["data_type"])
        items[prefix + "_cardinality"] = format_for_i18n(
            row["cardinality"]
        ).replace("'", '"')
        items[prefix + "_placeholder"] = format_for_i18n(row["input_example"])
        if row["allowed_values"] != "-":
            items[prefix + "_valueset"] = format_value_set_for_i18n(
                row["allowed_values"]
            )
        else:
            if items[prefix + "_type"] == "boolean":
                # default value set for boolean properties
                items[prefix + "_valueset"] = ["Yes", "No"]
            else:
                items[prefix + "_valueset"] = row["allowed_values"]
    return items


def extract_json_schema_properties(
    schema: Any,
    records: List[Dict[str, Any]],
    item_path: str = "Resource",
    keys_to_extract: List[str] = None,
) -> None:
    """Extract field metadata from plain and conditional JSON Schemas.

    Explicit source annotations take precedence over values inferred from JSON
    Schema constraints. Predicate-only schemas (if/contains/not) are not fields.
    """
    fields = {}

    def resolve(value):
        value = dict(value)
        seen = set()
        while "$ref" in value:
            ref = value["$ref"]
            if ref in seen:
                raise ValueError(f"Cyclic JSON Schema reference: {ref}")
            seen.add(ref)
            if not ref.startswith("#/"):
                raise ValueError(f"Only local JSON Schema references are supported: {ref}")
            target = schema
            try:
                for part in ref[2:].split("/"):
                    target = target[part.replace("~1", "/").replace("~0", "~")]
            except (KeyError, TypeError):
                raise ValueError(f"Unresolved JSON Schema reference: {ref}")
            if not isinstance(target, dict):
                raise ValueError(f"Reference does not point to a schema object: {ref}")
            value = {**target, **{k: v for k, v in value.items() if k != "$ref"}}
        return value

    def visit(value, path, required=False, conditional=False, collect=True, active_refs=()):
        if collect:
            entry = fields.setdefault(path, {"schemas": [], "required": False})
            entry["required"] |= required and not conditional
        if not isinstance(value, dict):
            return
        ref = value.get("$ref")
        if ref and ref in active_refs:
            raise ValueError(f"Recursive JSON Schema reference cannot be flattened: {ref}")
        if ref:
            active_refs = (*active_refs, ref)
        value = resolve(value)
        if collect:
            fields[path]["schemas"].append(value)
        for key, child in value.get("properties", {}).items():
            visit(child, f"{path}.{key}", key in value.get("required", []), conditional,
                  active_refs=active_refs)
        if isinstance(value.get("items"), dict):
            visit(value["items"], path, conditional=conditional, collect=False,
                  active_refs=active_refs)
        for keyword in ["allOf", "anyOf", "oneOf"]:
            for child in value.get(keyword, []):
                visit(child, path, conditional=conditional or keyword != "allOf",
                      collect=collect, active_refs=active_refs)
        for keyword in ["then", "else"]:
            if keyword in value:
                visit(value[keyword], path, conditional=True, collect=collect,
                      active_refs=active_refs)

    visit(schema, item_path, required=True)
    aliases = {"display_name": "title", "short_input_help": "input_help", "input_example": "example"}
    metadata = ["display_name", "description", "additional_information", "short_input_help", "input_example"]
    for path, entry in fields.items():
        fragments = entry["schemas"]
        if not any(set(fragment) & {"type", "properties", "items", "title", "display_name", "data_type", "enum"}
                   for fragment in fragments):
            continue
        combined = {}
        for fragment in fragments:
            for key, value in fragment.items():
                if key not in combined or combined[key] in (None, ""):
                    combined[key] = value
        value_schema = combined
        while value_schema.get("type") == "array" and isinstance(value_schema.get("items"), dict):
            value_schema = resolve(value_schema["items"])
        record = {"item": path}
        for key in metadata:
            record[key] = combined.get(key, combined.get(aliases.get(key), ""))
            if record[key] is None:
                record[key] = ""
        if not record["input_example"] and combined.get("examples"):
            record["input_example"] = ", ".join(map(str, combined["examples"]))
        allowed = combined.get("allowed_values", value_schema.get("enum", "-"))
        record["allowed_values"] = "-" if allowed in (None, "", []) else allowed
        dtype = value_schema.get("type", "object" if "properties" in value_schema else "")
        if dtype == "object":
            dtype = "BackboneElement"
        elif record["allowed_values"] != "-":
            dtype = "CodeableConcept"
        elif dtype == "number":
            dtype = "decimal"
        elif dtype == "string" and value_schema.get("format") in {"date", "date-time", "uri"}:
            dtype = {"date-time": "date"}.get(value_schema["format"], value_schema["format"])
        record["data_type"] = combined.get("data_type", dtype)
        low = 1 if entry["required"] else 0
        high = 1
        if combined.get("type") == "array":
            low = max(low, combined.get("minItems", 0)) if low else 0
            high = combined.get("maxItems", "*")
        record["cardinality"] = combined.get("cardinality", f"{low}..{high}")
        if keys_to_extract:
            record = {"item": path, **{key: record.get(key, combined.get(key, "")) for key in keys_to_extract}}
        records.append(record)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Converts a JSON Schema into an i18n JSON file."
    )
    parser.add_argument("schema_file", type=Path, help="path to a JSON Schema file (.json)")
    args = parser.parse_args(argv)
    if args.schema_file.suffix.lower() != ".json":
        parser.error("Only JSON Schema input (.json) is supported.")

    with args.schema_file.open(encoding="utf-8") as file:
        schema = json.load(file)
    records = []
    extract_json_schema_properties(schema, records)
    out_file_name = args.schema_file.stem + "_i18n.json"

    with open(out_file_name, "w", encoding="utf-8") as f:
        json.dump(convert_i18n(records), f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    main()
