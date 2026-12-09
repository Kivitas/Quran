"""Concrete predicate implementations for the PORK rule language.

Each predicate is computed from the scenario representation, the knowledge graph
or the evidence registries.  None of them searches raw text for a keyword and
returns a ruling; textual markers only determine *context* facts, which rules
then combine.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from ..exceptions import EvaluationError, UnknownPredicateError
from ..truth import FALSE, TRUE, UNKNOWN, TruthValue
from ..types import Scenario
from .context import AnalysisContext

PredicateFn = Callable[..., TruthValue]

#: Markers that indicate a non-performing relationship to the activity.
EXTERNAL_USE_MARKERS = (
    "hand sanitiser",
    "hand sanitizer",
    "sanitiser",
    "sanitizer",
    "surface",
    "disinfect",
    "cleaning",
    "clean a",
    "externally",
    "topical",
    "on the skin",
    "wipe",
    "detergent",
)
MEDICAL_MARKERS = (
    "prescribed",
    "prescription",
    "doctor",
    "medical",
    "treatment",
    "vaccine",
    "vaccination",
    "surgery",
    "therapy",
    "medication",
    "hospital",
    "patient",
)
NECESSITY_MARKERS = (
    "life-threatening",
    "life threatening",
    "emergency",
    "no alternative",
    "only option",
    "necessary",
    "necessity",
    "had to",
    "could die",
    "critical",
)
AUTHORIZATION_MARKERS = (
    "authorised",
    "authorized",
    "with permission",
    "written permission",
    "under contract",
    "bug bounty",
    "my own system",
    "my company",
    "scope",
    "signed off",
)
UNAUTHORIZED_MARKERS = (
    "without permission",
    "unauthorised",
    "unauthorized",
    "hack into",
    "break into",
    "steal",
    "exfiltrate",
    "bypass",
    "crack",
)
CAPABILITY_MARKERS = ("scanner", "detect", "defensive", "protect", "monitor", "audit tool", "analysis tool")
PROMOTION_MARKERS = ("promote", "promoting", "advertise", "advertising", "marketing", "encourage", "glorify", "incite", "campaign for")
DISCLOSURE_MARKERS = ("certified", "certification", "ingredients listed", "disclosed", "verified supplier", "known source")
UNDISCLOSED_MARKERS = (
    "undisclosed",
    "unknown",
    "not disclosed",
    "does not disclose",
    "doesn't disclose",
    "unspecified",
    "mystery",
    "secret recipe",
    "does not say",
    "doesn't say",
)
SEVERE_HARM_MARKERS = ("serious harm", "severe harm", "life-threatening", "dangerous", "lethal", "significant harm")
PUBLIC_BENEFIT_MARKERS = ("public benefit", "benefit to society", "helps people", "saves lives", "medical benefit")
INTEREST_ACTION_MARKERS = ("calculate", "calculator", "compute", "formula", "spreadsheet", "display", "show")
SOFTWARE_PURPOSE_MARKERS = {
    "gambling": ("gambling", "betting", "casino", "sportsbook"),
    "fraud": ("fraud", "scam", "phishing", "fake login", "carding", "money laundering"),
    "security": ("security", "vulnerability", "scanner", "pentest", "malware analysis", "encryption"),
    "ecommerce": ("e-commerce", "ecommerce", "online shop", "marketplace", "payment gateway", "checkout"),
    "interest": ("interest", "riba", "loan calculator", "mortgage calculator", "banking software"),
    "riba_processing": ("process loans", "lending platform", "credit scoring", "interest engine"),
    "education": ("education", "learning", "teaching", "school app"),
}
INTEREST_ROLES = ("teller", "loan officer", "credit analyst", "underwriter", "mortgage advisor", "interest rate", "lending")
INCIDENTAL_ROLES = ("software", "it support", "cleaner", "cleaning", "security guard", "cook", "driver", "receptionist", "developer", "programmer")


def _bool(value: bool | None) -> TruthValue:
    if value is None:
        return UNKNOWN
    return TRUE if value else FALSE


def build_resolver(ctx: AnalysisContext) -> Callable[[str, tuple[Any, ...]], TruthValue]:
    """Create a resolver bound to one analysis context."""

    s: Scenario = ctx.scenario

    def mode_in(*modes: str) -> TruthValue:
        return _bool(s.mode in {m.lower() for m in modes})

    def prop(name: str) -> TruthValue:
        return ctx.property_state(name)

    def has_attr(name: str) -> TruthValue:
        return _bool(ctx.attr(name))

    def text(markers: tuple[str, ...]) -> bool:
        return ctx.has_any(markers)

    def domain_in(*domains: str) -> TruthValue:
        return _bool(s.domain in {d.lower() for d in domains})

    def is_food() -> TruthValue:
        if s.domain == "food":
            return TRUE
        for mention in s.entities:
            entity = ctx.graph.get(mention.canonical)
            if entity is not None and entity.type == "food":
                return TRUE
        return FALSE

    def internal_consumption() -> TruthValue:
        if s.mode in {"not_doing", "depicting"} or s.negated:
            return FALSE
        if s.action and s.action.lower() in {"eat", "drink", "consume", "swallow", "ingest", "taste", "serve", "feed"}:
            return TRUE
        if s.action and s.action.lower() in {"sell", "buy", "manufacture", "develop", "write", "research", "discuss", "teach", "watch", "avoid"}:
            return FALSE
        if ctx.has_any(("eat", "eating", "drink", "drinking", "consume", "consuming", "swallow", "ingest")):
            return TRUE
        # Bare substance question: a prohibited food/substance mentioned in a
        # performing/asking scenario with no explicit non-consumption action is
        # treated as the default consumption/use case rather than left unknown.
        if s.mode in {"performing", "asking"} and not s.negated and s.entities:
            substance_types = {"food", "substance", "ingredient", "product", "material", "medicine"}
            for mention in s.entities:
                entity = ctx.graph.get(mention.canonical)
                if entity is not None and (
                    entity.type in substance_types
                    or entity.attributes.get("prohibited_substance") is True
                    or entity.attributes.get("intoxicant") is True
                ):
                    return TRUE
            if s.domain in {"food", "medicine", "hygiene"}:
                return TRUE
        return UNKNOWN

    def external_use() -> TruthValue:
        if ctx.attr("external_use") or text(EXTERNAL_USE_MARKERS):
            return TRUE
        if ctx.attr("internal_use"):
            return FALSE
        return UNKNOWN

    def medical_use() -> TruthValue:
        if ctx.attr("medical_use") or text(MEDICAL_MARKERS):
            return TRUE
        return UNKNOWN if s.domain == "medicine" else FALSE

    def necessity_established() -> TruthValue:
        if ctx.attr("necessity") and text(("no alternative", "only option", "had to", "must", "necessary", "necessity", "could die", "save a life", "save life", "protect life", "save her life", "save his life")):
            return TRUE
        if text(("no alternative", "only option", "could die")) and text(("emergency", "life-threatening", "life threatening", "critical")):
            return TRUE
        return FALSE if ctx.attr("alternative") else UNKNOWN

    def authorized_security() -> TruthValue:
        if ctx.attr("authorized"):
            return TRUE
        if text(AUTHORIZATION_MARKERS):
            return TRUE
        return FALSE if text(UNAUTHORIZED_MARKERS) else UNKNOWN

    def unauthorized_intent() -> TruthValue:
        if ctx.attr("unauthorized"):
            return TRUE
        if text(UNAUTHORIZED_MARKERS):
            return TRUE
        return FALSE

    def capability_only() -> TruthValue:
        if ctx.attr("capability_only") or text(CAPABILITY_MARKERS):
            return TRUE
        return UNKNOWN

    def promotes_prohibited() -> TruthValue:
        if ctx.attr("promotes") and any(
            ctx.entity_matches(node) for node in ("gambling", "alcohol", "khamr", "pork", "fraud", "theft", "haram_income")
        ):
            return TRUE
        return FALSE

    def disclosure_known() -> TruthValue:
        if ctx.attr("disclosed") or ctx.entity_matches("halal_certification") or text(DISCLOSURE_MARKERS):
            return TRUE
        return FALSE if text(UNDISCLOSED_MARKERS) else UNKNOWN

    def disclosure_unknown() -> TruthValue:
        if text(UNDISCLOSED_MARKERS):
            return TRUE
        return FALSE if disclosure_known() is TRUE else UNKNOWN

    def software_purpose() -> str | None:
        return ctx.attr_value("software_purpose")

    def software_purpose_haram() -> TruthValue:
        purpose = software_purpose()
        if purpose in {"gambling", "fraud"}:
            return TRUE
        # No prohibited purpose detected: ordinary development is not prohibited by default.
        return FALSE

    def interest_calculation_only() -> TruthValue:
        if ctx.attr("interest_calculation_only"):
            return TRUE
        if ctx.attr_value("software_purpose") == "interest" and text(INTEREST_ACTION_MARKERS):
            return TRUE
        if text(("calculate interest", "calculating interest", "interest calculator", "interest calculation")):
            return TRUE
        return FALSE

    def bank_role() -> str | None:
        return ctx.attr_value("bank_role")

    def role_directly_riba() -> TruthValue:
        if bank_role() == "direct" or text(INTEREST_ROLES):
            return TRUE
        if bank_role() == "incidental" or text(INCIDENTAL_ROLES):
            return FALSE
        return UNKNOWN

    def role_incidental() -> TruthValue:
        if bank_role() == "incidental" or text(INCIDENTAL_ROLES):
            return TRUE
        if bank_role() == "direct" or text(INTEREST_ROLES):
            return FALSE
        return UNKNOWN

    def contains_entity(node_id: str) -> TruthValue:
        from ..knowledge.relationships import RelationType

        wanted = node_id.lower()
        if ctx.entity_matches(wanted):
            return TRUE
        relations = {
            RelationType.CONTAINS,
            RelationType.PART_OF,
            RelationType.DERIVED_FROM,
            RelationType.FACILITATES,
            RelationType.USED_FOR,
        }
        for mention in ctx.mention_ids():
            for _relation, target, _weight in ctx.graph.targets(mention, relations):
                if target == wanted or ctx.graph.is_a(target, wanted):
                    return TRUE
        return FALSE

    def disagreement_exists() -> TruthValue:
        return _bool(bool(ctx.attr("scholarly_disagreement")))

    def harm_present() -> TruthValue:
        if ctx.attr("harm"):
            return TRUE
        if prop("harmful") is TRUE or prop("deception") is TRUE or prop("theft") is TRUE:
            return TRUE
        return UNKNOWN

    def harm_severe() -> TruthValue:
        if ctx.attr("harm_severe") or text(SEVERE_HARM_MARKERS):
            return TRUE
        return FALSE

    def for_men() -> TruthValue:
        if ctx.has_any((" for men", "for a man", "male", " as a man", "men's")):
            return TRUE
        if ctx.has_any((" for women", "for a woman", "female", " as a woman", "women's")):
            return FALSE
        return UNKNOWN

    def for_women() -> TruthValue:
        if ctx.has_any((" for women", "for a woman", "female", " as a woman", "women's")):
            return TRUE
        if ctx.has_any((" for men", "for a man", "male", " as a man", "men's")):
            return FALSE
        return UNKNOWN

    def ambiguity_present(key: str) -> TruthValue:
        return _bool(key in s.ambiguity)

    def missing_info(key: str) -> TruthValue:
        return _bool(any(item.key == key for item in s.missing_information))

    def fictional() -> TruthValue:
        return _bool(ctx.attr("fictional"))

    def educational() -> TruthValue:
        if s.mode in {"teaching", "discussing", "reporting"}:
            return TRUE
        return _bool(ctx.attr("educational"))

    def research() -> TruthValue:
        if s.mode == "researching":
            return TRUE
        return _bool(ctx.attr("research"))

    def unverified_rule_allowed() -> TruthValue:
        return _bool(ctx.config.allow_unverified_rules)

    handlers: dict[str, PredicateFn] = {
        # context / domain
        "domain_is": lambda domain: domain_in(domain),
        "domain_in": domain_in,
        "topic_is": lambda topic: _bool(s.topic == topic or any(t == topic for t in s.topics)),
        "topic_in": lambda *topics: _bool(bool({s.topic, *s.topics} & set(topics))),
        "mode_is": lambda mode: mode_in(mode),
        "mode_in": mode_in,
        "performing": lambda: mode_in("performing"),
        "discussing": lambda: mode_in("discussing"),
        "teaching": lambda: mode_in("teaching"),
        "reporting": lambda: mode_in("reporting"),
        "selling": lambda: mode_in("selling"),
        "buying": lambda: mode_in("buying"),
        "manufacturing": lambda: mode_in("manufacturing"),
        "facilitating": lambda: mode_in("facilitating"),
        "encouraging": lambda: mode_in("encouraging"),
        "preventing": lambda: mode_in("preventing"),
        "depicting": lambda: mode_in("depicting"),
        "researching": lambda: mode_in("researching"),
        "observing": lambda: mode_in("observing"),
        "asking": lambda: mode_in("asking"),
        "accidental": lambda: mode_in("accidental"),
        "coerced": lambda: mode_in("coerced"),
        "not_doing": lambda: mode_in("not_doing"),
        "other_actor": lambda: mode_in("other_actor"),
        "self_actor": lambda: _bool(s.actor_kind == "self"),
        "third_party_actor": lambda: _bool(s.actor_kind == "other"),
        "negated": lambda: _bool(s.negated),
        "hypothetical": lambda: _bool(s.hypothetical),
        "conditional": lambda: _bool(s.conditional),
        "question": lambda: _bool(bool(ctx.attr("question"))),
        "statement": lambda: _bool(not ctx.attr("question")),
        "temporal_is": lambda tense: _bool(s.temporal == tense),
        "repeated": lambda: _bool(s.repetition),
        "completed": lambda: _bool(s.completed),
        "ongoing": lambda: _bool(s.ongoing),
        "action_is": lambda action: _bool(ctx.action_is(action)),
        "object_is": lambda obj: _bool(ctx.object_is(obj)),
        "intent_is": lambda intent: _bool(s.intention == intent),
        "purpose_is": lambda purpose: _bool(s.purpose == purpose),
        "context_is": lambda value: _bool(s.context == value),
        # entities
        "entity_matches": lambda node: _bool(ctx.entity_matches(node)),
        "mentioned": lambda node: _bool(ctx.entity_matches(node)),
        "contains_entity": contains_entity,
        "entity_in": lambda *ids: _bool(any(ctx.entity_matches(node) for node in ids)),
        "has_property": lambda name: prop(name),
        "property_unknown": lambda name: _bool(ctx.property_is_unknown(name)),
        "is_food": is_food,
        "is_meat": lambda: _bool(ctx.entity_matches("meat") or ctx.entity_matches("poultry")),
        "intoxicant_present": lambda: prop("intoxicant"),
        "intoxicating_beverage_present": lambda: _bool(
            prop("intoxicating_beverage") is TRUE
            or any(ctx.entity_matches(node) for node in ("khamr", "wine", "beer", "spirits", "alcohol"))
        ),
        "pork_present": lambda: _bool(
            ctx.entity_matches("pork")
            or ctx.entity_matches("pig")
            or prop("pork_derived") is TRUE
        ),
        "animal_derived": lambda: prop("animal_derived"),
        "animal_origin_known": lambda: _bool(
            any(
                (ctx.graph.property_value(node, "animal_origin") not in (None, "unknown"))
                for node in ctx.mention_ids()
            )
        ),
        "animal_origin_unknown": lambda: _bool(
            any(
                (entity := ctx.graph.get(node)) is not None
                and entity.attributes.get("animal_origin") == "unknown"
                for node in ctx.mention_ids()
            )
        ),
        "unknown_ingredient": lambda: _bool(
            ctx.property_is_unknown("animal_origin") or ctx.entity_matches("e_number") or ctx.entity_matches("emulsifier")
        ),
        "object_unknown": lambda: _bool(not s.entities and not s.objects),
        "not_prohibited_entity": lambda: _bool(
            not any(ctx.graph.property_value(node, "prohibited_substance") is True for node in ctx.mention_ids())
        ),
        # certification and disclosure
        "halal_certified": lambda: _bool(ctx.entity_matches("halal_certification") or ctx.has_any(("certified halal", "halal certified", "halal certificate"))),
        "certification_known": lambda: disclosure_known(),
        "slaughter_method_known": lambda: _bool(
            ctx.has_any(("hand slaughter", "zabiha", "zabihah", "mechanically slaughtered", "mechanical slaughter", "stunned", "stunning", "slaughtered by", "slaughter method"))
        ),
        "disclosure_known": disclosure_known,
        "disclosure_unknown": disclosure_unknown,
        "unknown_ingredients": disclosure_unknown,
        # use and necessity
        "external_use": external_use,
        "internal_consumption": internal_consumption,
        "medical_use": medical_use,
        "necessity_established": necessity_established,
        "emergency_context": lambda: _bool(ctx.attr("emergency") or text(("emergency", "life-threatening", "life threatening", "critical condition", "overdose"))),
        "public_benefit": lambda: _bool(ctx.attr("public_benefit") or text(PUBLIC_BENEFIT_MARKERS)),
        "intoxicant_consumption": lambda: _bool(prop("intoxicant") is TRUE and internal_consumption() is TRUE),
        "pork_consumption": lambda: _bool((ctx.entity_matches("pork") or prop("pork_derived") is TRUE) and internal_consumption() is TRUE),
        "consumption_only": lambda: _bool(s.mode == "observing"),
        # security / software
        "authorized_security": authorized_security,
        "authorised_security": authorized_security,
        "unauthorized_intent": unauthorized_intent,
        "capability_only": capability_only,
        "defensive_purpose": lambda: _bool(capability_only() is TRUE and text(("defend", "protect", "detect", "monitor", "audit"))),
        "software_purpose_known": lambda: _bool(software_purpose() is not None),
        "software_purpose_haram": software_purpose_haram,
        "software_purpose_is": lambda purpose: _bool(software_purpose() == purpose),
        "interest_calculation_only": interest_calculation_only,
        "financial_riba": lambda: _bool(
            ctx.entity_matches("riba")
            or prop("riba_based") is TRUE
            or contains_entity("riba") is TRUE
            or (s.domain == "finance" and ctx.has_any(("interest", "riba", "mortgage", "loan", "credit card", "overdraft")))
        ),
        "financial_gambling": lambda: _bool(
            ctx.entity_matches("gambling")
            or ctx.entity_matches("gambling_app")
            or prop("gambling") is TRUE
            or contains_entity("gambling") is TRUE
        ),
        "gambling_involvement": lambda: _bool(
            (ctx.entity_matches("gambling") or ctx.entity_matches("gambling_app") or prop("gambling") is TRUE)
            and mode_in("performing", "selling", "buying", "manufacturing", "facilitating", "encouraging") is TRUE
        ),
        "market_speculation": lambda: _bool(prop("speculative") is TRUE or ctx.entity_matches("speculation")),
        "bank_role_known": lambda: _bool(bank_role() is not None or text(INTEREST_ROLES) or text(INCIDENTAL_ROLES)),
        "role_directly_riba": role_directly_riba,
        "role_incidental": role_incidental,
        # content and purpose
        "fictional_context": fictional,
        "educational_context": educational,
        "research_context": research,
        "reporting_context": lambda: _bool(s.mode in {"reporting", "discussing"} or bool(s.quoted_claims)),
        "content_about_prohibited": lambda: _bool(
            s.mode in {"discussing", "teaching", "depicting", "reporting", "researching"}
            and any(ctx.entity_matches(node) for node in ("gambling", "alcohol", "khamr", "pork", "theft", "fraud"))
        ),
        "prohibited_entity_present": lambda: _bool(
            any(ctx.entity_matches(node) for node in ("gambling", "alcohol", "khamr", "pork", "theft", "fraud"))
        ),
        "promotes_prohibited": promotes_prohibited,
        "facilitates_prohibited": lambda: _bool(
            mode_in("facilitating", "selling", "manufacturing", "encouraging") is TRUE
            and any(ctx.entity_matches(node) for node in ("gambling", "gambling_app", "fraud", "theft", "haram_income"))
        ),
        # ethics
        "harm_present": harm_present,
        "harm_severe": harm_severe,
        "for_men": for_men,
        "for_women": for_women,
        "travel_context": lambda: _bool(ctx.attr("travel")),
        "prayer_delay": lambda: _bool(ctx.attr("prayer_delay")),
        "friday_fast": lambda: _bool(ctx.attr("friday_fast")),
        "handshake_present": lambda: _bool(ctx.attr("handshake")),
        "quran_translation": lambda: _bool(ctx.attr("quran_translation")),
        "zakat_relative": lambda: _bool(ctx.attr("zakat_relative")),
        "abortion_present": lambda: _bool(ctx.attr("abortion")),
        "smoking_present": lambda: _bool(ctx.attr("smoking")),
        "domestic_abuse": lambda: _bool(ctx.attr("domestic_abuse")),
        "working_dog": lambda: _bool(ctx.attr("working_dog")),
        "gender_unspecified": lambda: _bool(for_men() is UNKNOWN and for_women() is UNKNOWN),
        "ambiguity_present": ambiguity_present,
        "missing_info": missing_info,
        "deception_present": lambda: _bool(text(("deception", "deceive", "lying", "lie", "fraud", "scam", "cheat", "mislead")) or (prop("deception") is TRUE)),
        "theft_present": lambda: _bool(prop("theft") is TRUE),
        "consent_present": lambda: _bool(text(("consent", "with permission", "agreed", "mutual agreement")) and not text(("without consent", "without permission"))),
        "data_privacy_risk": lambda: _bool(prop("personal_data") is TRUE or ctx.entity_matches("tracking") or ctx.entity_matches("surveillance")),
        "animal_welfare_issue": lambda: _bool(ctx.entity_matches("animal_welfare") or (ctx.entity_matches("animal") and text(("cruel", "abuse", "harm", "hurt")))),
        "environmental_harm": lambda: _bool(ctx.entity_matches("pollution") or ctx.entity_matches("waste")),
        # jurisprudence
        "scholarly_disagreement_exists": disagreement_exists,
        "disagreement_exists": disagreement_exists,
        "madhhab_is": lambda school: _bool(ctx.madhhab == school),
        "madhhab_in": lambda *schools: _bool(ctx.madhhab in schools),
        "strict_mode": lambda: _bool(ctx.config.strict_mode),
        "allow_unverified_rules": unverified_rule_allowed,
        "rule_applied": lambda rule_id: _bool(s.facts.get(f"rule:{rule_id}") is TRUE),
    }

    def resolver(name: str, args: tuple[Any, ...]) -> TruthValue:
        handler = handlers.get(name)
        if handler is None:
            raise UnknownPredicateError(name)
        try:
            value = handler(*args)
        except TypeError as exc:
            raise EvaluationError(f"Predicate {name} received invalid arguments {args!r}: {exc}") from exc
        if isinstance(value, bool):
            return TRUE if value else FALSE
        if isinstance(value, TruthValue):
            return value
        raise EvaluationError(f"Predicate {name} returned unsupported value {value!r}")

    return resolver


def available_predicates() -> list[str]:
    """Names implemented by this module (used by diagnostics)."""

    # Build a throwaway context-free resolver to enumerate names without a scenario.
    dummy = AnalysisContext.__new__(AnalysisContext)
    dummy.scenario = Scenario()
    from ..config import Config
    from ..knowledge.graph import KnowledgeGraph

    dummy.graph = KnowledgeGraph()
    dummy.config = Config()
    dummy._cache = {}
    # The handlers dict is closed over; introspect by probing a known attribute.
    return sorted(_KNOWN_PREDICATES)


_KNOWN_PREDICATES = {
    "domain_is", "domain_in", "topic_is", "topic_in", "mode_is", "mode_in", "performing",
    "discussing", "teaching", "reporting", "selling", "buying", "manufacturing", "facilitating",
    "encouraging", "preventing", "depicting", "researching", "observing", "asking", "accidental",
    "coerced", "not_doing", "other_actor", "self_actor", "third_party_actor", "negated",
    "hypothetical", "conditional", "question", "statement", "temporal_is", "repeated",
    "completed", "ongoing", "action_is", "object_is", "intent_is", "purpose_is", "context_is",
    "entity_matches", "mentioned", "entity_in", "contains_entity", "has_property", "property_unknown", "is_food",
    "is_meat", "intoxicant_present", "intoxicating_beverage_present", "pork_present",
    "animal_derived", "animal_origin_known", "animal_origin_unknown", "unknown_ingredient",
    "object_unknown", "not_prohibited_entity", "halal_certified", "certification_known",
    "slaughter_method_known", "disclosure_known", "disclosure_unknown", "unknown_ingredients",
    "external_use", "internal_consumption", "medical_use", "necessity_established",
    "emergency_context", "public_benefit", "intoxicant_consumption", "pork_consumption",
    "consumption_only", "authorized_security", "authorised_security", "unauthorized_intent",
    "capability_only", "defensive_purpose", "software_purpose_known", "software_purpose_haram",
    "software_purpose_is", "interest_calculation_only", "financial_riba", "financial_gambling",
    "gambling_involvement", "market_speculation", "bank_role_known", "role_directly_riba",
    "role_incidental", "fictional_context", "educational_context", "research_context",
    "reporting_context", "content_about_prohibited", "prohibited_entity_present", "promotes_prohibited",
    "facilitates_prohibited", "harm_present", "harm_severe", "deception_present", "theft_present",
    "for_men", "for_women", "gender_unspecified", "travel_context", "prayer_delay", "friday_fast",
    "handshake_present", "quran_translation", "zakat_relative", "abortion_present", "smoking_present",
    "domestic_abuse", "working_dog", "ambiguity_present", "missing_info",
    "consent_present", "data_privacy_risk", "animal_welfare_issue", "environmental_harm",
    "scholarly_disagreement_exists", "disagreement_exists", "madhhab_is", "madhhab_in",
    "strict_mode", "allow_unverified_rules", "rule_applied",
}
