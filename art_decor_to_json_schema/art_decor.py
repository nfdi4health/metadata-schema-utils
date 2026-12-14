"""Read ART-DECOR exports once into immutable, normalized concepts."""

from collections import defaultdict
from dataclasses import dataclass
from html.parser import HTMLParser

from . import nfdi4health as profile
from .conditions import Cardinality, CardinalityRule, ConversionError, Path, multiplicity, parse_cardinality


class _Text(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)

    def handle_starttag(self, tag, attrs):
        if tag in {"p", "br", "li", "div"}:
            self.parts.append(" ")

    def handle_endtag(self, tag):
        if tag in {"p", "li", "div"}:
            self.parts.append(" ")


def plain_text(value):
    parser = _Text()
    parser.feed(value)
    parser.close()
    return " ".join("".join(parser.parts).split())


def texts(values, language):
    selected = [value for value in values if value.get("language", language) == language]
    if not selected:
        selected = [value for value in values if value.get("language", "").split("-")[0] == language.split("-")[0]]
    return tuple(plain_text(value["#text"]) for value in selected if value.get("#text"))


@dataclass(frozen=True)
class Concept:
    path: Path
    kind: str
    datatype: str
    rule: CardinalityRule
    title: str = ""
    description: str = ""
    input_help: str = ""
    example: str = ""
    additional_information: str = ""
    allowed_values: tuple[str, ...] = ()
    unsigned: bool = False

    @property
    def repeated(self):
        return self.rule.base.repeated


def read_concept(source, path, language):
    # Rule text and vocabulary labels stay English, even when display text is
    # requested in another language, so comparisons still match enum values.
    sections = defaultdict(list)
    notes = []
    for comment in texts(source.get("comment", []), "en-US"):
        heading, separator, body = comment.partition(":")
        if separator:
            sections[heading].append(body.strip())
            if heading.strip().lower() == "additional information":
                notes.append(body.strip())
    cards = sections["Cardinality"]
    declared = multiplicity(
        str(source.get("minimumMultiplicity", "0")) + ".." +
        str(source.get("maximumMultiplicity", "1")))
    # Exports may repeat a rule using terminology codes. The first version uses
    # the human-readable labels; multiplicities are the fallback when no rule exists.
    rule = parse_cardinality(cards[0] if cards else str(declared), profile.canonical_path)
    if not path and (rule.branches or rule.contains):
        raise ConversionError("Conditional cardinalities on the Resource wrapper are unsupported")
    kind = source.get("type")
    if kind not in {"group", "item"}:
        raise ConversionError("expected concept type 'group' or 'item'")
    domains = source.get("valueDomain", [])
    if len(domains) > 1:
        raise ConversionError("multiple value domains are unsupported")
    domain = domains[0] if domains else {}
    # ART-DECOR's broad types (such as quantity) may need the more specific
    # original type to distinguish integer counts from decimal measurements.
    hints = sections["Data type in Excel version"]
    hint = hints[0] if hints else None
    datatype = "BackboneElement" if kind == "group" else hint or domain.get("type")
    datatype = {"unsigned integer": "integer"}.get(datatype, datatype)
    titles = texts(source.get("desc", []), language)
    names = texts(source.get("name", []), language)
    labels = tuple(dict.fromkeys(
        label
        for choices in domain.get("conceptList", [])
        for concept in choices.get("concept", [])
        for label in texts(concept.get("name", []), "en-US")
    ))
    examples = [plain_text(value["#text"]) for value in domain.get("example", [])
                if value.get("#text")] if kind == "item" else []
    return Concept(
        path, kind, datatype, rule,
        title=" ".join(titles) if titles else names[0] if names else "",
        description=" ".join(texts(source.get("rationale", []), language)),
        input_help=" ".join(texts(source.get("operationalization", []), language)),
        example=", ".join(examples) if kind == "item" else "",
        additional_information=" ".join(notes), allowed_values=labels, unsigned=hint == "unsigned integer",
    )


def read_datasets(datasets, language="en-US"):
    if isinstance(datasets, dict):
        datasets = [datasets]
    concepts = {}

    def walk(sources, parent=()):
        for source in sources:
            properties = source.get("property", [])
            declared = properties[0].get("name") if properties else None
            name = declared or "Resource." + ".".join((*parent, source.get("shortName", "")))
            path = profile.canonical_path(name)
            if not declared and source.get("shortName") == "resource" and not parent:
                path = ()
            if any(not part for part in path):
                raise ConversionError("A concept needs a property name or shortName")
            if path in concepts:
                raise ConversionError(f"Duplicate concept path: {'.'.join(path) or 'Resource'}")
            try:
                concepts[path] = read_concept(source, path, language)
            except ConversionError as error:
                raise ConversionError(f"{'.'.join(path) or 'Resource'}: {error}") from error
            walk(source.get("concept", []), path)

    for dataset in datasets:
        if not isinstance(dataset, dict) or not isinstance(dataset.get("concept"), list):
            raise ConversionError("Expected an ART-DECOR dataset object with a 'concept' list")
        walk(dataset["concept"])

    # Custom metadata schemata have one shared parent
    # Its presence becomes mandatory only when a child rule requires it
    needs_custom_metadata = any(
        path[:1] == profile.CUSTOM_METADATA and len(path) > 1 for path in concepts)

    if profile.CUSTOM_METADATA not in concepts and needs_custom_metadata:
        card = Cardinality(0, 1)
        concepts[profile.CUSTOM_METADATA] = Concept(profile.CUSTOM_METADATA, "group", "BackboneElement",
            CardinalityRule(card, card, source_text=str(card)), title="Custom metadata")

    if not concepts:
        raise ConversionError("No supported concepts found in the supplied datasets")

    return concepts
