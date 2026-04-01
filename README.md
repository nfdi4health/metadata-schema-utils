# metadata-schema-utils

This repository contains a set of Python scripts for managing and converting metadata schemas between different formats, including CSV, JSON Schema, Dataverse TSV, and i18n JSON files.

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

### 2. Schema to i18n JSON (`schema_to_i18n_json.py`)

This script converts either a metadata schema CSV or a JSON Schema into an i18n JSON file, typically used for internationalization and providing human-readable labels and descriptions in applications.

#### Usage
```bash
python schema_to_i18n_json/schema_to_i18n_json.py schema_file
```

#### Arguments
- `schema_file`: Path to the input schema file (must be `.csv` or `.json`).

### 3. CSV to JSON Schema (`csv_to_json_schema.py`)

This script converts a metadata schema defined in a CSV file into a JSON Schema.

**Note:** This script relies on a project-specific, non-standard CSV input format. It is primarily intended for use within the context of the original project and may not be directly applicable to other CSV-based metadata definitions without modification.

#### Usage
```bash
python csv_to_json_schema/csv_to_json_schema.py [options] csv_file
```

#### Arguments
- `csv_file`: Path to the input CSV file.

#### Options
- `-c`, `--no-conditions`: Do not parse conditions from cardinalities.
- `-p`, `--postprocess`: Path to a custom Python script for post-processing the generated JSON Schema.

## Installation

Ensure you have the required dependencies installed. Some scripts may require additional packages. You can find `requirements.txt` files in the respective script directories.

```bash
pip install -r csv_to_json_schema/requirements.txt
pip install -r schema_to_i18n_json/requirements.txt
```
