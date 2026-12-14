# metadata-schema-utils

This repository contains a set of Python scripts for managing and converting metadata schemas between ART-DECOR JSON, JSON Schema, Dataverse TSV, and i18n JSON files.

## Scripts overview

### 1. JSON Schema to Dataverse TSV (`json_schema_to_dataverse_tsv.py`)

This script converts a [JSON Schema](https://json-schema.org/) into a [Dataverse custom metadata block](https://guides.dataverse.org/en/latest/admin/metadatacustomization.html) in TSV format.

#### Usage
```bash
python json_schema_to_dataverse_tsv/json_schema_to_dataverse_tsv.py [options] json_schema_file
```

#### Arguments
- `json_schema_file`: Path to the input JSON Schema file.

#### Options
- `-n`, `--name`: Set the name of the metadata block. If not provided, the filename is used.
- `-f`, `--flatten`: Flatten the property hierarchy.
- `-r`, `--no-required`: Do not mark any fields as required in the output TSV.
- `-o`, `--output-field-lists`: Output lists of controlled vocabulary, float, integer, and boolean fields to stdout.

### 2. JSON Schema to i18n JSON (`json_schema_to_i18n_json.py`)

This script converts a JSON Schema into an i18n JSON file, typically used for internationalization and providing human-readable labels and descriptions in applications.

#### Usage
```bash
python json_schema_to_i18n_json/json_schema_to_i18n_json.py schema_file
```

#### Arguments
- `schema_file`: Path to the input JSON Schema file (`.json`).

Output is written to `<input_name>_i18n.json` in the current directory. For JSON
Schema input the extractor reads titles, descriptions, input help, examples,
types, enums, local `$ref` vocabularies, required fields, and array bounds. It also
finds definitions inside `allOf`, `then`, and `else`, including the conditional
layout produced by the ART-DECOR converter.

### 3. ART-DECOR to JSON Schema (`art_decor_to_json_schema`)

This tool merges ART-DECOR dataset JSON exports into a JSON Schema.

#### Usage
```bash
python -m art_decor_to_json_schema \
  core.json \
  design.json \
  nutri.json \
  chronicdiseases.json \
  recordlinkage.json \
  -o MDS_V4_0_generated.json
```

#### Arguments
- `json_files`: One or more ART-DECOR dataset JSON files. Supply files
  together to resolve their cross-dataset conditions. Input file order does not
  matter.

#### Options
- `-o`, `--output`: Output path; defaults to `MDS_V4_0_full.json` in the current
  directory. An input dataset cannot be used as the output path.
- `-c`, `--no-conditions`: Omit conditional cardinality and contributor-role rules.
- `--language`: Language for titles, descriptions, and help text; defaults to
  `en-US`. Vocabulary values and cardinality expressions use the English labels
  supplied in these exports.
- `-p`, `--postprocess`: Optional Python module defining `postprocess(schema)`
  and returning the resulting schema.

The implementation separates ART-DECOR normalization (`art_decor.py`), typed
cardinality and expression parsing (`conditions.py`), JSON Schema rendering
(`json_schema.py`), and NFDI4Health conventions (`nfdi4health.py`).

## Installation

Ensure you have the required dependencies installed. Some scripts may require additional packages. You can find `requirements.txt` files in the respective script directories.

```bash
pip install -r art_decor_to_json_schema/requirements.txt
```

Run the test suite with `pytest`.