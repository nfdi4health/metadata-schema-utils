"""Render normalized concepts and compact their validation constraints."""

import copy
import json
from collections import Counter, defaultdict

from . import nfdi4health as profile
from .conditions import ConversionError, Junction
from .vocabularies import DEFINITIONS


JSON_SCHEMA_VERSION = "https://json-schema.org/draft/2020-12/schema"
JSON_TYPES = {
    "string": "string", "text": "string", "identifier": "string", "code": "string",
    "boolean": "boolean", "integer": "integer", "count": "integer", "quantity": "number",
    "decimal": "number", "date": "string", "datetime": "string", "time": "string",
    "uri": "string", "url": "string", "BackboneElement": "object",
}


def signature(schema):
    # JSON serialization distinguishes true from 1, which Python equality does not.
    return json.dumps(schema, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def conjunction(schemas):
    """Merge only constraints with a known conjunction; retain allOf otherwise."""
    schemas = [schema for schema in schemas if schema is not True and schema != {}]
    if any(schema is False for schema in schemas):
        return False
    result = {}
    for schema in schemas:
        for key, value in schema.items():
            if key not in result:
                result[key] = value
            elif signature(result[key]) == signature(value):
                continue
            elif key == "properties":
                properties = dict(result[key])
                for name, child in value.items():
                    properties[name] = conjunction([properties[name], child]) if name in properties else child
                result[key] = properties
            elif key == "required":
                result[key] = list(dict.fromkeys([*result[key], *value]))
            elif key == "items":
                result[key] = conjunction([result[key], value])
            elif key in {"minItems", "minLength", "minimum"}:
                result[key] = max(result[key], value)
            elif key in {"maxItems", "maxLength", "maximum"}:
                result[key] = min(result[key], value)
            else:
                # Preserve both constraints when there is no explicit merge rule
                # Overwriting one with dict.update() could weaken validation
                return {"allOf": schemas}
    return result


def conditional(predicate, then, otherwise):
    if signature(then) == signature(otherwise):
        return then
    return {"if": predicate, **({"then": then} if then != {} else {}),
            **({"else": otherwise} if otherwise != {} else {})}


def combine_conditions(conditions):
    # Called separately for each object or array-item scope
    # Identical predicates at different locations must not combine their requirements
    groups = {}
    for condition in conditions:
        if condition == {}:
            continue
        key = signature(condition["if"]) if isinstance(condition, dict) and "if" in condition else None
        groups.setdefault(key, []).append(condition)
    result = []
    for key, group in groups.items():
        if key is None:
            result.append(conjunction(group))
        else:
            result.append(conditional(group[0]["if"],
                conjunction([rule.get("then", {}) for rule in group]),
                conjunction([rule.get("else", {}) for rule in group])))
    return result


class SchemaRenderer:
    def __init__(self, concepts):
        self.concepts = concepts
        self.children = defaultdict(list)
        self.conditions = defaultdict(list)
        self.predicate_names = {}
        for path, concept in concepts.items():
            if concept.datatype not in JSON_TYPES:
                raise ConversionError(f"{'.'.join(path)}: unsupported data type {concept.datatype!r}")
            if not path:
                continue
            parent = concepts.get(path[:-1])
            if parent is None and len(path) > 1:
                raise ConversionError(f"Missing parent concept for {'.'.join(path)}")
            if parent is not None and parent.kind != "group":
                raise ConversionError(f"Parent of {'.'.join(path)} is not a group")
            self.children[path[:-1]].append(path)

    def wrap(self, path, leaf, context=(), predicate=False):
        if path[:len(context)] != context:
            raise ConversionError(f"Cannot evaluate {'.'.join(path)} within {'.'.join(context)}")
        # Build from the leaf outward
        # A predicate searches arrays with contains, a validation constraint applies to every item with items
        for length in range(len(path), len(context), -1):
            prefix = path[:length]
            if length < len(path) and self.concepts[prefix].repeated:
                leaf = {"type": "array", "contains" if predicate else "items": leaf}
            leaf = {"properties": {prefix[-1]: leaf}}
            if predicate:
                # properties alone also succeeds when the tested field is absent
                leaf["required"] = [prefix[-1]]
        return leaf

    def predicate(self, expression, context=()):
        if isinstance(expression, Junction):
            result = {expression.operator: [self.predicate(term, context) for term in expression.terms]}
        else:
            path = expression.path
            if path not in self.concepts:
                raise ConversionError(f"Conditional rule references unknown concept {'.'.join(path)}")
            concept = self.concepts[path]
            values = list(expression.values)
            if concept.datatype == "boolean":
                for index, value in enumerate(values):
                    if isinstance(value, str):
                        if value.lower() not in {"yes", "no", "true", "false"}:
                            raise ConversionError(f"Invalid boolean comparison value {value!r}")
                        values[index] = value.lower() in {"yes", "true"}
            if values == [None]:
                present = self.wrap(path, {}, context, predicate=True)
                null = self.wrap(path, {"type": "null"}, context, predicate=True)
                result = {"anyOf": [{"not": present}, null]}
                if expression.operator == "!=":
                    result = {"not": result}
            else:
                value = {"enum": values}
                if concept.repeated:
                    value = {"contains": value}
                if expression.operator == "!=":
                    value = {"not": value}
                result = self.wrap(path, value, context, predicate=True)
        name = profile.predicate_name(expression, context)
        if name:
            self.predicate_names.setdefault(signature(result), name)
        return result

    def constraint(self, concept, card, context):
        path = concept.path
        if card.maximum == 0:
            return self.wrap(path, False, context)
        leaf = {}
        base = concept.rule.base

        if concept.repeated:
            if card.minimum > base.minimum:
                leaf["minItems"] = card.minimum
            if card.maximum is not None and (base.maximum is None or card.maximum < base.maximum):
                leaf["maxItems"] = card.maximum
        elif card.minimum and not base.minimum and JSON_TYPES[concept.datatype] == "string":
            leaf["minLength"] = 1
        if not leaf and not card.minimum:
            return {}
        local = {"properties": {path[-1]: leaf}} if leaf else {}
        if card.minimum:
            local["required"] = [path[-1]]
        if path[:-1] != context and self.concepts[path[:-1]].repeated:
            local = {"items": local}
        result = self.wrap(path[:-1], local, context)
        if card.minimum and profile.required_container(path) and not context:
            result["required"] = list(profile.required_container(path))
        return result

    def condition(self, concept):
        rule = concept.rule
        references = [concept.path, *(path for branch in rule.branches for path in branch.condition.references)]

        # Choose the deepest array shared by the target and every referenced field
        # This prevents one contributor or assessment from satisfying another's rule
        contexts = [concept.path[:length] for length in range(1, len(concept.path))
                    if self.concepts[concept.path[:length]].repeated
                    and all(path[:length] == concept.path[:length] and len(path) > length for path in references)]
        context = contexts[-1] if contexts else ()
        result = self.constraint(concept, rule.otherwise, context)

        # Nest from the end so the first matching source branch takes precedence
        for branch in reversed(rule.branches):
            result = conditional(self.predicate(branch.condition, context),
                                 self.constraint(concept, branch.cardinality, context), result)
        self.conditions[context].append(result)

    def object_schema(self, path):
        properties = {child[-1]: self.field(self.concepts[child]) for child in self.children[path]}
        required = [child[-1] for child in self.children[path]
                    if self.concepts[child].rule.base.minimum and not self.concepts[child].rule.branches
                    and child not in profile.OPTIONAL_FIELDS]
        if not path and any(profile.required_container(child) and concept.rule.base.minimum
                            and not concept.rule.branches for child, concept in self.concepts.items()):
            required.append(profile.CUSTOM_METADATA[-1])
        schema = {"type": "object", "properties": properties, "additionalProperties": False}
        if required:
            schema["required"] = list(dict.fromkeys(required))
        conditions = combine_conditions(self.conditions[path])
        if conditions:
            schema["allOf"] = conditions
        return schema

    def field(self, concept):
        rule = concept.rule
        if concept.path and not rule.branches and rule.base.maximum == 0:
            return False
        annotations = {key: value for key, value in {
            "title": concept.title, "description": concept.description, "input_help": concept.input_help,
            "example": concept.example, "additional_information": concept.additional_information,
        }.items() if value}
        if concept.kind == "group":
            value = self.object_schema(concept.path)
        else:
            value = {"type": JSON_TYPES[concept.datatype]}
            if concept.datatype in {"uri", "url", "date", "datetime", "time"}:
                value["format"] = {"url": "uri", "date": "date-time", "datetime": "date-time"}.get(concept.datatype, concept.datatype)
            if concept.unsigned:
                value["minimum"] = 0
            labels = concept.allowed_values
            if concept.datatype == "code" and labels:
                reference = labels[0].replace(" ", "_")
                if len(labels) == 1 and reference in DEFINITIONS:
                    value = {"$ref": "#/$defs/" + reference}
                elif not (len(labels) == 1 and labels[0].startswith(profile.OPEN_VOCABULARIES)):
                    value["enum"] = list(labels)

        # Inline enums already supply the i18n choices
        # Keep separate source labels only when they add information, such as a named ISO vocabulary placeholder
        if concept.allowed_values and list(concept.allowed_values) != value.get("enum"):
            annotations["allowed_values"] = list(concept.allowed_values)
        if concept.repeated:
            schema = {**annotations, "type": "array", "items": value}
            if rule.base.minimum:
                schema["minItems"] = rule.base.minimum
            if rule.base.maximum is not None:
                schema["maxItems"] = rule.base.maximum
        else:
            schema = {**annotations, **value}
            if rule.base.minimum and schema.get("type") == "string":
                schema["minLength"] = 1
        schema["cardinality"] = rule.source_text
        schema["data_type"] = {"code": "CodeableConcept", "quantity": "decimal", "count": "integer"}.get(concept.datatype, concept.datatype)
        if self.parse_conditions and rule.contains:
            if not concept.repeated:
                raise ConversionError("'containing at least one' requires an array")
            contains = []
            for expression in rule.contains:
                predicate = self.predicate(expression, concept.path)
                message = profile.contributor_message(concept.path, expression)
                if message:
                    predicate["errorMessage"] = message
                contains.append({"contains": predicate})
            schema.setdefault("allOf", []).extend(contains)
        return schema

    def render(self, parse_conditions=True):
        self.parse_conditions = parse_conditions
        root = self.concepts.get(())
        if root is not None and (root.kind != "group" or root.repeated):
            raise ConversionError("Resource must be a non-repeatable group")

        if parse_conditions:
            for concept in self.concepts.values():
                if concept.rule.branches:
                    try:
                        self.condition(concept)
                    except ConversionError as error:
                        raise ConversionError(f"{'.'.join(concept.path) or 'Resource'}: {error}") from error
        schema = self.field(root) if root is not None else self.object_schema(())
        return add_definitions({"$schema": JSON_SCHEMA_VERSION, **schema}, self.predicate_names)


def add_definitions(schema, names):
    """Reuse repeated predicate clauses and include only reachable definitions."""
    counts = Counter()
    predicates = {}

    def clauses(predicate):
        key = signature(predicate)
        if key in names:
            counts[key] += 1
            predicates[key] = predicate
        for keyword in ["allOf", "anyOf"]:
            for child in predicate.get(keyword, []):
                clauses(child)
        if isinstance(predicate.get("not"), dict):
            clauses(predicate["not"])

    def collect(value):
        if isinstance(value, dict):
            if "if" in value:
                clauses(value["if"])
            for child in value.values():
                collect(child)
        elif isinstance(value, list):
            for child in value:
                collect(child)

    collect(schema)
    references = {}
    available = dict(DEFINITIONS)
    for key, count in counts.items():
        name = names[key]
        reference = {"$ref": "#/$defs/" + name}

        # Estimate savings before extracting a shared clause; small ones stay inline
        if count < 2 or len(key) * (count - 1) <= len(signature(reference)) * count + len(name):
            continue
        suffix = 2
        while name in available:
            name = names[key] + str(suffix)
            suffix += 1
        references[key] = {"$ref": "#/$defs/" + name}
        available[name] = predicates[key]

    def rewrite_predicate(value, root=True):
        if root and signature(value) in references:
            return references[signature(value)]
        result = {}
        for key, child in value.items():
            if key in {"allOf", "anyOf"}:
                result[key] = [rewrite_predicate(part) for part in child]
            elif key == "not" and isinstance(child, dict):
                result[key] = rewrite_predicate(child)
            else:
                result[key] = child
        return result

    def rewrite(value):
        if isinstance(value, list):
            return [rewrite(child) for child in value]
        if isinstance(value, dict):
            return {key: rewrite_predicate(child) if key == "if" else rewrite(child) for key, child in value.items()}
        return value

    schema = rewrite(schema)
    for key, reference in references.items():
        # Start each definition with its body, not a reference back to itself
        available[reference["$ref"].split("/")[-1]] = rewrite_predicate(predicates[key], root=False)
    definitions = {}

    def include(value):
        if isinstance(value, dict):
            reference = value.get("$ref", "")
            if reference.startswith("#/$defs/"):
                name = reference.split("/")[-1]
                if name not in definitions:
                    definitions[name] = copy.deepcopy(available[name])
                    include(definitions[name])
            for child in value.values():
                include(child)
        elif isinstance(value, list):
            for child in value:
                include(child)

    # Follow references transitively
    # Unreachable candidates and unused ISO lists are left out.
    include(schema)
    if definitions:
        return {"$schema": schema["$schema"], "$defs": definitions, **schema}
    return schema
