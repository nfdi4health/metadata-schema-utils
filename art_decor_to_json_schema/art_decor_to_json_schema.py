"""Convert ART-DECOR dataset exports into a combined JSON Schema."""

import argparse
import importlib.util
import json
import sys
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from art_decor_to_json_schema.art_decor import read_datasets
from art_decor_to_json_schema.conditions import ConversionError
from art_decor_to_json_schema.json_schema import SchemaRenderer


class JSONSchemaGenerator:
    """Normalize exports, then render a complete schema in one pass."""

    def __init__(self, language="en-US"):
        self.language = language
        self.warnings = []

    def from_art_decor(self, datasets, parse_conditions=True):
        self.nodes = read_datasets(datasets, self.language)
        self.schema = SchemaRenderer(self.nodes).render(parse_conditions)
        return self.schema


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("json_files", nargs="+", type=Path, help="ART-DECOR dataset JSON files to merge")
    parser.add_argument("-o", "--output", type=Path, default=Path("MDS_V4_0_full.json"), help="output JSON Schema (default: MDS_V4_0_full.json)")
    parser.add_argument("-c", "--no-conditions", action="store_false", dest="parse_conditions", help="omit conditional cardinality rules")
    parser.add_argument("--language", default="en-US", help="language of labels and descriptions (default: en-US)")
    parser.add_argument("-p", "--postprocess", type=Path, help="optional Python module exposing postprocess(schema)")
    args = parser.parse_args(argv)

    try:
        if any(args.output.resolve() == p.resolve() for p in args.json_files):
            raise ConversionError("Output must not overwrite an input dataset")

        datasets = [json.loads(p.read_text(encoding="utf-8")) for p in args.json_files]

        generator = JSONSchemaGenerator(args.language)

        schema = generator.from_art_decor(datasets, args.parse_conditions)

        if args.postprocess:
            spec = importlib.util.spec_from_file_location("schema_postprocess", args.postprocess)
            if spec is None or spec.loader is None:
                raise ConversionError("Postprocessor must be a Python module file")
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            schema = module.postprocess(schema)

        result = json.dumps(schema, indent=2, ensure_ascii=False) + "\n"
        args.output.write_text(result, encoding="utf-8")
    except (OSError, ValueError, TypeError, KeyError) as exc:
        parser.exit(2, f"error: {exc}\n")
    for warning in generator.warnings:
        print(warning, file=sys.stderr)


if __name__ == "__main__":
    main()
