"""NFDI4Health naming conventions and application-specific schema annotations."""

import re

from .conditions import Comparison, Junction


CUSTOM_METADATA_ROOTS = {
    "DietAssessment": "dietAssessment",
    "ChronicDiseasesEpidemiology": "chronicDiseasesEpidemiology",
    "RecordLinkage": "recordLinkage",
    "diet_assessment": "dietAssessment",
    "chronic_diseases_epidemiology": "chronicDiseasesEpidemiology",
    "record_linkage": "recordLinkage",
}
CUSTOM_METADATA = ("customMetadata",)
# The consuming application assigns the identifier; users need not supply it
OPTIONAL_FIELDS = {("identifier",)}
# These labels describe external vocabularies and are not literal enum choices
OPEN_VOCABULARIES = ("Alpha-2 codes from ISO", "Lower level ICD-10")


def canonical_path(value):
    parts = value.strip().split(".")
    if parts[0] == "Resource":
        parts = parts[1:]
    elif parts[0] == "Design":
        parts[0] = "design"
    if parts and parts[0] in CUSTOM_METADATA_ROOTS:
        parts[:1] = ["customMetadata", CUSTOM_METADATA_ROOTS[parts[0]]]
    if parts[:2] == ["provenance", "data_source"]:
        parts[1] = "dataSource"
    if parts[:2] == ["type", "classification"]:
        parts[:2] = ["classification", "type"]
    if parts[:2] == ["design", "imaging"]:
        parts.insert(1, "dataSource")
    return tuple(parts)


def required_container(path):
    # Requiring a nested property alone does not require its parent to exist
    return CUSTOM_METADATA if path[:-1] == CUSTOM_METADATA else ()


def contributor_message(path, expression):
    if path != ("contributors",) or not isinstance(expression, Junction) or expression.operator != "anyOf":
        return None
    terms = expression.terms
    paths = {("contributors", "personal", "type"), ("contributors", "organisational", "type")}
    for role in ["Creator/Author", "Contact"]:
        if (len(terms) == 2 and all(isinstance(term, Comparison)
                and term.operator == "==" and term.values == (role,) for term in terms)
                and {term.path for term in terms} == paths):
            return f'At least one contributor of type "{role}" is required'
    return None


def predicate_name(expression, context=()):
    """Give reused predicates stable names that describe their local meaning."""
    if not isinstance(expression, Comparison):
        return None
    aliases = {
        (("classification", "type"), "!=", ("Harmonisation project",)): "isNonHarmonisationProject",
        (("classification", "type"), "==", ("Study", "Substudy", "Data collection event")): "isStudySubstudyOrDataCollectionEvent",
        (("classification", "type"), "==", ("Registry", "Secondary data source")): "isRegistryOrSecondaryDataSource",
    }
    signature = (expression.path, expression.operator, expression.values)
    if not context and signature in aliases:
        return aliases[signature]
    path = expression.path[len(context):]
    words = [*path, "Equals" if expression.operator == "==" else "NotEquals"]
    words.extend(str(value) for value in expression.values)
    name = "condition" + "".join(word[:1].upper() + word[1:] for word in re.findall(r"\w+", " ".join(words)))
    return name[:80]
