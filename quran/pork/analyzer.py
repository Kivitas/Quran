"""Scenario construction: deterministic linguistic analysis into a Scenario."""

from __future__ import annotations

import re
from typing import Any

from ..domains.base import DomainMatch
from ..domains.registry import DomainRegistry
from ..jurisprudence.consensus import ConsensusRegistry
from ..jurisprudence.disagreement import DisagreementRegistry
from ..knowledge.graph import KnowledgeGraph
from ..language.ambiguity import (
    AMBIGUITY_RULES,
    AmbiguityRule,
    detect_ambiguities,
    detect_multi_question,
)
from ..language.conditions import analyze_conditions, is_hypothetical
from ..language.dependency import extract_dependencies
from ..language.entities import EntityRecognizer
from ..language.grammar import AUXILIARIES, noun_phrases
from ..language.intent import Role, activity_verbs, classify_mode, detect_actor, is_intentional
from ..language.lemmatizer import lemmatize
from ..language.multilingual import canonicalize_terms, capabilities
from ..language.negation import detect_negation
from ..language.normalizer import normalize
from ..language.parser import Document, parse
from ..language.quotations import extract_quotations
from ..language.temporal import analyze_temporal
from ..language.tokenizer import is_question
from ..types import EntityMention, MissingInformation, Scenario

_NATURE_CONTEXT = re.compile(r"\b(?:river|lake|stream|canal|pond|ocean|sea|shore)\b")
_FINANCE_INTEREST = re.compile(
    r"\b(?:money|finance|financial|bank|loan|loans|savings|debt|investment|stock|stocks|credit|rate|rates|mortgage|riba|usury|apr)\b"
)
_CURIOSITY_INTEREST = re.compile(r"\binterest\s+(?:in|of|for)\b")
_EATING_CONTEXT = re.compile(r"\b(?:eat|eats|eating|ate|fruit|fruits|palm|dried)\b")
_BAT_ANIMAL_CONTEXT = re.compile(
    r"\b(?:keep|keeps|keeping|own|owns|owning|pet|pets|animal|animals|wildlife|zoo|cage|fly|flies|flying|fruit\s+bat|vampire\s+bat)\b"
)
_BAT_TOOL_CONTEXT = re.compile(
    r"\b(?:use|uses|using|used|play|plays|playing|swing|swinging|hit|hits|hitting|baseball|cricket|wooden|sport|sports|game|games|equipment)\b"
)
_MOUSE_DEVICE_CONTEXT = re.compile(
    r"\b(?:use|uses|using|used|computer|computers|click|clicks|clicking|cursor|pc|laptop|keyboard|wireless|device|devices|screen|gaming|scroll|scrolling|pointer)\b"
)
_MOUSE_ANIMAL_CONTEXT = re.compile(
    r"\b(?:keep|keeps|keeping|own|owns|owning|pet|pets|cage|animal|animals|rodent|wildlife|field\s+mouse|house\s+mouse|trap)\b"
)
_CRICKET_INSECT_CONTEXT = re.compile(
    r"\b(?:eat|eats|eating|ate|insect|insects|edible|food|protein|bug|bugs|chirp|chirping|swarm|pest|pests|keep|keeps|keeping|own|owns|owning|pet|pets|cage|animal|animals|wildlife|farm|farming)\b"
)
_CRICKET_SPORT_CONTEXT = re.compile(
    r"\b(?:play|plays|playing|watch|watches|watching|match|matches|game|games|sport|sports|team|teams|stadium|tournament|toss|wicket|bowler|batsman)\b"
)
_TURKEY_BIRD_CONTEXT = re.compile(
    r"\b(?:eat|eats|eating|ate|roast|roasted|bird|meat|food|cook|cooking|stuffing)\b"
)
_TURKEY_COUNTRY_CONTEXT = re.compile(
    r"\b(?:visit|visits|visiting|travel|travelling|traveling|trip|country|tour|tourist|istanbul|ankara)\b"
)
_JORDAN_RIVER_CONTEXT = re.compile(
    r"\b(?:river|rivers|baptize|baptized|baptism|water|swim|swimming|bank)\b"
)
_JORDAN_COUNTRY_CONTEXT = re.compile(
    r"\b(?:visit|visits|visiting|travel|travelling|traveling|trip|country|amman|tourism|tour|tourist|border|passport)\b"
)
_JORDAN_PERSON_CONTEXT = re.compile(
    r"\b(?:name|named|naming|person|actor|actress|michael|son|daughter|baby|boy|girl|marry|marriage)\b"
)
_AUSTIN_CITY_CONTEXT = re.compile(
    r"\b(?:visit|visits|visiting|travel|travelling|traveling|trip|city|texas|tour|tourist)\b"
)
_AUSTIN_PERSON_CONTEXT = re.compile(
    r"\b(?:name|named|naming|person|actor|actress|son|daughter|baby|boy|girl|marry|marriage)\b"
)
_PHOENIX_BIRD_CONTEXT = re.compile(
    r"\b(?:bird|birds|fire|myth|myths|mythical|mythology|ash|ashes|rebirth|animal|keep|own|pet|pets|eat|eats|eating|ate)\b"
)
_PHOENIX_CITY_CONTEXT = re.compile(
    r"\b(?:visit|visits|visiting|travel|travelling|traveling|trip|city|arizona|tour|tourist)\b"
)


class Analyzer:
    """Builds a :class:`Scenario` from raw text."""

    def __init__(
        self,
        graph: KnowledgeGraph,
        domains: DomainRegistry,
        *,
        disagreement: DisagreementRegistry | None = None,
        consensus: ConsensusRegistry | None = None,
        ambiguity_rules: tuple[AmbiguityRule, ...] = AMBIGUITY_RULES,
    ) -> None:
        self.graph = graph
        self.domains = domains
        self.recognizer = EntityRecognizer(graph.aliases())
        self.disagreement = disagreement or DisagreementRegistry()
        self.consensus = consensus or ConsensusRegistry()
        self.ambiguity_rules = ambiguity_rules

    # -- individual stages ------------------------------------------------
    def normalize(self, text: str):
        return normalize(text)

    def document(self, text: str) -> Document:
        return parse(text)

    def entities(self, text: str) -> list[EntityMention]:
        return self.recognizer.recognize(text)

    def semantic_roles(self, document: Document) -> dict[str, list[str]]:
        deps = extract_dependencies(document.text)
        roles: dict[str, list[str]] = {"subject": [], "object": [], "purpose": [], "prepositional": []}
        for dep in deps:
            if dep.relation == "nsubj":
                roles["subject"].append(dep.dependent)
            elif dep.relation == "dobj":
                roles["object"].append(dep.dependent)
            elif dep.relation == "purpose":
                roles["purpose"].append(dep.dependent)
            else:
                roles["prepositional"].append(dep.dependent)
        return roles

    def relationships(self, document: Document) -> list[tuple[str, str, str]]:
        return [(d.governor, d.relation, d.dependent) for d in extract_dependencies(document.text)]

    def negation(self, text: str):
        return detect_negation(text)

    def conditions(self, document: Document):
        return analyze_conditions(document.text, document.clause_texts())

    def temporal(self, text: str):
        return analyze_temporal(text)

    def quotations(self, text: str):
        return extract_quotations(text)

    def intent(self, text: str, *, question: bool, third_person: bool):
        return classify_mode(text, question=question, third_person=third_person)

    def domain_match(self, text: str, mentions: list[EntityMention]) -> DomainMatch | None:
        entity_domains: list[str] = []
        for mention in mentions:
            entity = self.graph.get(mention.canonical)
            if entity:
                entity_domains.extend(entity.domains)
        match = self.domains.match(text, entity_domains)
        # Prefer a topic named after a recognised entity over a keyword-only guess,
        # so "adopt a child" is filed under adoption rather than children.
        if match is not None:
            domain = self.domains.get(match.domain)
            topic_ids = {topic.id for topic in (domain.topics if domain else ())}
            preferred = sorted({m.canonical for m in mentions} & topic_ids)
            if preferred:
                match.topic = preferred[0]
        return match

    def _neutralize_homonyms(self, text: str) -> str:
        """Remove ambiguous words that have a non-religious sense in context."""
        out = text
        if _NATURE_CONTEXT.search(text):
            out = re.sub(r"\bbanks?\b", "", out)
        if _CURIOSITY_INTEREST.search(text) and not _FINANCE_INTEREST.search(text):
            out = re.sub(r"\binterests?\b", "", out)
        if _EATING_CONTEXT.search(text):
            out = re.sub(r"\bdates?\b", "", out)
        return re.sub(r"\s+", " ", out)

    @staticmethod
    def _dedupe_mentions(mentions: list[EntityMention]) -> list[EntityMention]:
        """Keep one mention per canonical entity in first-seen order."""
        seen: set[str] = set()
        unique: list[EntityMention] = []
        for mention in mentions:
            if mention.canonical in seen:
                continue
            seen.add(mention.canonical)
            unique.append(mention)
        return unique

    def _disambiguate_mentions(self, text: str, mentions: list[EntityMention]) -> list[EntityMention]:
        """Drop mentions whose alias is being used in a homonym sense."""
        flags: dict[str, bool] = {}

        def hit(key: str, pattern: re.Pattern[str]) -> bool:
            if key not in flags:
                flags[key] = bool(pattern.search(text))
            return flags[key]

        definite_animal = False
        kept: list[EntityMention] = []
        for mention in mentions:
            canonical = mention.canonical
            surface = mention.surface.lower()
            if canonical in {"bat_animal", "mouse_animal", "cricket_insect"}:
                definite_animal = True
            if canonical == "bank" and hit("nature", _NATURE_CONTEXT):
                continue
            if (
                canonical == "riba"
                and surface.startswith("interest")
                and hit("curiosity", _CURIOSITY_INTEREST)
                and not hit("finance", _FINANCE_INTEREST)
            ):
                continue
            if canonical == "dating" and surface in {"date", "dates"} and hit("eating", _EATING_CONTEXT):
                mention.canonical = "date_fruit"
            if canonical == "bat" and surface in {"bat", "bats"}:
                if hit("bat_animal", _BAT_ANIMAL_CONTEXT):
                    mention.canonical = "bat_animal"
                    definite_animal = True
                elif hit("bat_tool", _BAT_TOOL_CONTEXT):
                    mention.canonical = "bat_tool"
            if canonical == "mouse" and surface in {"mouse", "mice"}:
                if hit("mouse_device", _MOUSE_DEVICE_CONTEXT):
                    mention.canonical = "mouse_device"
                elif hit("mouse_animal", _MOUSE_ANIMAL_CONTEXT):
                    mention.canonical = "mouse_animal"
                    definite_animal = True
            if canonical == "cricket" and surface in {"cricket", "crickets"}:
                if hit("cricket_insect", _CRICKET_INSECT_CONTEXT):
                    mention.canonical = "cricket_insect"
                    definite_animal = True
                elif hit("cricket_sport", _CRICKET_SPORT_CONTEXT):
                    mention.canonical = "cricket_sport"
            if canonical == "turkey" and surface in {"turkey", "turkeys"}:
                if hit("turkey_bird", _TURKEY_BIRD_CONTEXT):
                    mention.canonical = "turkey_bird"
                elif hit("turkey_country", _TURKEY_COUNTRY_CONTEXT):
                    mention.canonical = "turkey_country"
            if canonical == "jordan" and surface == "jordan":
                if hit("jordan_river", _JORDAN_RIVER_CONTEXT):
                    mention.canonical = "jordan_river"
                elif hit("jordan_country", _JORDAN_COUNTRY_CONTEXT):
                    mention.canonical = "jordan_country"
                elif hit("jordan_person", _JORDAN_PERSON_CONTEXT):
                    mention.canonical = "jordan_person"
            if canonical == "austin" and surface == "austin":
                if hit("austin_city", _AUSTIN_CITY_CONTEXT):
                    mention.canonical = "austin_city"
                elif hit("austin_person", _AUSTIN_PERSON_CONTEXT):
                    mention.canonical = "austin_person"
            if canonical == "phoenix" and surface == "phoenix":
                if hit("phoenix_bird", _PHOENIX_BIRD_CONTEXT):
                    mention.canonical = "phoenix_bird"
                elif hit("phoenix_city", _PHOENIX_CITY_CONTEXT):
                    mention.canonical = "phoenix_city"
            kept.append(mention)
        if definite_animal:
            kept = [
                m
                for m in kept
                if not (m.canonical == "pets" and m.surface.lower() in {"pet", "pets"})
            ]
        return kept

    # -- full analysis ----------------------------------------------------
    def analyze(self, text: str, trace: Any | None = None) -> Scenario:
        def stage(name: str) -> None:
            if trace is not None:
                trace.stage(name)

        scenario = Scenario(text=text)
        stage("normalisation")
        normalized = self.normalize(text)
        scenario.normalized = normalized.normalized
        scenario.language = normalized.language
        if trace is not None:
            trace.detail(f"language={normalized.language}, replacements={normalized.replacements}")

        multilingual = canonicalize_terms(normalized.normalized, scenario.language)
        if multilingual.canonical_terms:
            scenario.notes.append(f"Multilingual term mapping: {', '.join(multilingual.canonical_terms)}")
            if trace is not None:
                trace.detail(f"multilingual mappings: {multilingual.replacements}")

        stage("tokenisation and lemmatisation")
        document = self.document(normalized.normalized)
        scenario.sentences = document.sentences
        scenario.clauses = document.clause_texts()
        scenario.tokens = [token.text for token in document.tokens if token.is_word]
        scenario.lemmas = document.lemmas
        if trace is not None:
            trace.detail(f"tokens={len(scenario.tokens)}, sentences={len(scenario.sentences)}")

        stage("phrase extraction")
        phrases = noun_phrases(scenario.tokens)
        if trace is not None:
            trace.detail(f"noun phrases: {[p.text for p in phrases[:8]]}")

        stage("entity recognition")
        mentions = self.entities(normalized.normalized)
        mentions = self._disambiguate_mentions(normalized.normalized, mentions)
        mentions = self._dedupe_mentions(mentions)
        scenario.entities = mentions
        if trace is not None:
            trace.decision(
                "entities: " + (", ".join(f"{m.surface}->{m.canonical}" for m in mentions) or "none")
            )

        stage("semantic role identification")
        roles = self.semantic_roles(document)
        scenario.relationships = self.relationships(document)
        if trace is not None:
            trace.detail(f"semantic roles: {roles}")

        stage("negation analysis")
        negation = self.negation(normalized.normalized)
        scenario.negated = negation.negated
        scenario.negation_scope = negation.scope
        if trace is not None and negation.cues:
            trace.decision(
                f"negation cues {negation.cues} target={negation.target} negated={negation.negated}"
            )

        stage("conditional and temporal analysis")
        conditionals = self.conditions(document)
        scenario.conditions = list(conditionals.conditions)
        scenario.conditional = conditionals.has_conditionals
        temporal = self.temporal(normalized.normalized)
        scenario.temporal = temporal.profile.tense
        scenario.repetition = temporal.profile.repetition
        scenario.completed = temporal.profile.completed
        scenario.ongoing = temporal.profile.ongoing
        scenario.hypothetical = is_hypothetical(normalized.normalized) or any(
            condition.kind == "if" for condition in scenario.conditions
        )
        if trace is not None and scenario.conditions:
            trace.decision(f"conditions: {[c.text for c in scenario.conditions]}")

        stage("quotation and attribution analysis")
        quotations = self.quotations(text)
        scenario.quoted_claims = quotations.claims
        if trace is not None and quotations.claims:
            trace.decision(f"quoted claims: {[c.attribution for c in quotations.claims]}")

        stage("intent and activity-mode classification")
        question = is_question(normalized.normalized)
        actor, actor_kind = detect_actor(normalized.normalized)
        third_person = actor_kind == "other"
        intent = self.intent(normalized.normalized, question=question, third_person=third_person)
        mode = intent.role
        domain_text = self._neutralize_homonyms(normalized.normalized)
        domain_match = self.domain_match(domain_text, mentions)
        activity = self._activity(normalized.normalized, document, roles)
        domain_match = self._refine_domain(domain_match, activity, normalized.normalized)
        if mode is Role.ASKING and (mentions or domain_match or activity):
            mode = Role.PERFORMING
        if mode is Role.PERFORMING and negation.negated and negation.target == "action":
            mode = Role.NOT_DOING
        if intent.role is Role.ASKING and domain_match is None and not mentions:
            mode = Role.ASKING
        scenario.mode = mode.value
        scenario.actor = actor
        scenario.actor_kind = actor_kind
        scenario.action = activity
        scenario.actions = activity_verbs(normalized.normalized)
        if trace is not None:
            trace.decision(f"mode={mode.value}, actor={actor_kind}, action={activity}")

        stage("scenario reconstruction")
        primary = self._primary_entity(mentions)
        scenario.object = primary.canonical if primary else self._head_object(phrases)
        scenario.objects = [m.surface for m in mentions]
        scenario.purpose = self._purpose(normalized.normalized, mentions, primary)
        scenario.intention = "intentional" if is_intentional(normalized.normalized) else None
        if is_intentional(normalized.normalized) is False:
            scenario.intention = "accidental"
        scenario.attributes.update(
            self._attributes(
                normalized.normalized,
                question=question,
                mode=mode,
                mentions=mentions,
                negation=negation,
                quotations=quotations,
                primary=primary,
                domain_match=domain_match,
            )
        )
        if domain_match is not None:
            scenario.domain = domain_match.domain
            scenario.topic = domain_match.topic
            scenario.topics = [domain_match.topic] if domain_match.topic else []
            scenario.domain_scores = self.domains.score(normalized.normalized)[0]
        scenario.modifiers = [m.surface for m in mentions]
        if trace is not None:
            trace.decision(
                f"domain={scenario.domain}, topic={scenario.topic}, object={scenario.object}, purpose={scenario.purpose}"
            )

        stage("ambiguity and completeness analysis")
        ambiguity = detect_ambiguities(normalized.normalized, rules=self.ambiguity_rules)
        scenario.ambiguity = list(ambiguity.flags)
        scenario.missing_information = list(ambiguity.missing)
        if scenario.attributes.get("software_purpose"):
            self._drop_information(scenario, "software_purpose")
        if scenario.mode in {
            "discussing",
            "teaching",
            "reporting",
            "researching",
            "depicting",
            "coerced",
            "accidental",
        } or scenario.attributes.get("software_purpose") in {"gambling", "fraud"}:
            self._drop_information(scenario, "gambling_involvement")
        if scenario.attributes.get("external_use") or scenario.mode in {
            "depicting",
            "fictional",
            "coerced",
            "accidental",
        }:
            self._drop_information(scenario, "alcohol_use")
        if scenario.attributes.get("disclosed"):
            self._drop_information(scenario, "slaughter_method")
        if scenario.attributes.get("authorized") or scenario.attributes.get("unauthorized"):
            self._drop_information(scenario, "security_authorisation")
        if detect_multi_question(normalized.normalized):
            scenario.ambiguity.append("multiple_questions")
            scenario.missing_information.append(
                MissingInformation(
                    "multiple_questions",
                    "Several questions are combined; analyse them separately for a precise answer.",
                    ["reasoning.scope"],
                )
            )
        if scenario.domain and domain_match and domain_match.margin < 0.75 and domain_match.runner_up:
            scenario.ambiguity.append("competing_domains")
            scenario.notes.append(
                f"Domain interpretation may be ambiguous between {scenario.domain} and {domain_match.runner_up}."
            )
        self._add_food_information_gaps(scenario, mentions)
        self._attach_disagreement(scenario, normalized.normalized)
        self._attach_capability(scenario, normalized.normalized)
        self._set_scholarly_context(scenario)

        scenario.notes.append(f"Language support: {capabilities().get(scenario.language, 'term-level only')}")
        if trace is not None:
            trace.decision(
                f"ambiguities={scenario.ambiguity}, missing={[m.key for m in scenario.missing_information]}"
            )
        return scenario

    # -- helpers ----------------------------------------------------------
    def _activity(self, text: str, document: Document, roles: dict[str, list[str]]) -> str | None:
        verbs = activity_verbs(text)
        if verbs:
            return verbs[0]
        framing = {"write", "read", "talk", "speak", "explain", "discuss", "research", "study", "watch", "teach", "develop", "build", "make", "create", "produce"}
        for dependency in extract_dependencies(document.text):
            if dependency.relation == "nsubj":
                lemma = lemmatize(dependency.governor)
                if lemma in AUXILIARIES or lemma in framing:
                    continue
                return lemma
        for token in document.tokens:
            if token.is_word:
                lemma = lemmatize(token.lower)
                if lemma in {"work", "use", "watch", "play", "listen", "read", "study", "research", "develop", "build", "write", "sell", "buy", "make", "produce", "trade", "invest", "gamble", "lie", "steal", "smoke", "fast", "pray", "travel", "drive", "wear", "share", "post", "download", "install", "hack", "test", "pay", "own", "keep", "consume", "serve", "purchase", "donate"}:
                    return lemma
        return verbs[0] if verbs else None

    def _primary_entity(self, mentions: list[EntityMention]) -> EntityMention | None:
        if not mentions:
            return None
        concrete = {"food", "substance", "ingredient", "product", "activity", "finance", "media", "technology", "material", "medical", "legal", "institution", "process", "relationship", "clothing", "body_modification", "worship", "place", "role", "profession", "object"}
        def rank(mention: EntityMention) -> tuple[bool, int, int]:
            entity = self.graph.get(mention.canonical)
            return (entity is not None and entity.type in concrete, len(mention.surface), -mention.start)

        ranked = sorted(mentions, key=rank, reverse=True)
        return ranked[0]

    def _head_object(self, phrases) -> str | None:
        for phrase in reversed(phrases):
            head = phrase.head.lower()
            if head not in {"is", "are", "be", "it", "this", "that", "i", "you"}:
                return head
        return None

    def _purpose(self, text: str, mentions: list[EntityMention], primary: EntityMention | None) -> str | None:
        purpose_map = {
            "gambling_app": "gambling",
            "fraud_app": "fraud",
            "security_scanner": "security",
            "ecommerce_platform": "trade",
            "automated_trading": "speculation",
            "sports_betting": "gambling",
            "casino": "gambling",
            "lottery": "gambling",
        }
        if primary and primary.canonical in purpose_map:
            return purpose_map[primary.canonical]
        match = re.search(r"\b(?:for|to|towards|toward)\s+(?:a\s+|an\s+|the\s+)?([a-z][a-z\- ]{2,30})", text)
        if match:
            candidate = match.group(1).strip().split(" ")[0]
            if candidate in {"gambling", "betting", "fraud", "interest", "riba", "charity", "education", "security", "spying", "surveillance", "war", "alcohol"}:
                return candidate
        for mention in mentions:
            if mention.canonical in {"gambling", "fraud", "surveillance", "war", "alcohol"}:
                return mention.canonical
        return None

    def _attributes(
        self,
        text: str,
        *,
        question: bool,
        mode: Role,
        mentions: list[EntityMention],
        negation: Any,
        quotations: Any,
        primary: EntityMention | None,
        domain_match: DomainMatch | None,
    ) -> dict[str, Any]:
        def has(*markers: str) -> bool:
            return any(marker in text for marker in markers)

        attributes: dict[str, Any] = {
            "question": question,
            "quoted": quotations.has_quotation,
            "statement": not question,
            "external_use": has("hand sanitiser", "hand sanitizer", "sanitiser", "sanitizer", "surface", "disinfect", "topical", "on the skin", "wipe", "cleaning product"),
            "internal_use": has("eat", "eating", "drink", "drinking", "swallow", "consume", "consume", "ingest"),
            "medical_use": has("prescribed", "prescription", "doctor", "medical", "treatment", "vaccine", "vaccination", "surgery", "hospital", "patient"),
            "emergency": has("emergency", "life-threatening", "life threatening", "critical condition", "overdose"),
            "necessity": has("necessary", "necessity", "no alternative", "only option", "had to", "must", "could die", "save a life", "save life", "protect life", "save her life", "save his life"),
            "authorized": has("authorised", "authorized", "with permission", "written permission", "under contract", "bug bounty", "scope", "my own system", "my company"),
            "unauthorized": has("without permission", "unauthorised", "unauthorized", "hack into", "break into", "exfiltrate"),
            "capability_only": has("scanner", "detect", "defensive", "protect", "audit tool"),
            "fictional": has("fiction", "fictional", "novel", "story", "screenplay", "character", "movie", "film", "anime"),
            "educational": has("teach", "teaching", "explain", "explaining", "lesson", "article", "book", "course", "educate"),
            "research": has("research", "researching", "study", "studying", "investigate", "investigating", "analysis"),
            "promotes": has("promote", "promoting", "advertise", "advertising", "marketing", "encourage", "glorify", "incite"),
            "prevents": has("prevent", "preventing", "campaign against", "campaigning against", "warn", "discourage"),
            "disclosed": has("certified", "certification", "disclosed", "listed ingredients", "verified supplier"),
            "undisclosed": has("undisclosed", "unknown", "not disclosed", "unspecified", "mystery"),
            "public_benefit": has("public benefit", "benefit to society", "saves lives", "medical benefit", "helps people"),
            "harm": has("harm", "hurt", "injure", "damage", "danger", "abuse", "hit", "beat", "violence"),
            "harm_severe": has("serious harm", "severe harm", "life-threatening", "lethal"),
            "alternative": has("alternative", "other option", "instead"),
            "travel": has("travel", "travelling", "traveling", "journey", "safar"),
            "prayer_delay": bool(
                re.search(
                    r"\b(?:delay|delaying|postpone|postponing|miss|missing|skip|skipping|late)\b.{0,25}\b(?:prayer|salah|salat|fajr|dhuhr|asr|maghrib|isha)\b"
                    r"|\b(?:prayer|salah|salat)\b.{0,25}\b(?:delay|delaying|postpone|postponing|miss|missing|late)\b",
                    text,
                )
            ),
            "friday_fast": bool(re.search(r"\bfriday\b", text)) and has("fast", "fasting"),
            "handshake": has("handshake", "shake hands", "shaking hands", "shake a hand"),
            "quran_translation": has("translation", "translated") and has("quran", "qur'an", "koran"),
            "zakat_relative": has("zakat", "zakah") and has("relative", "relatives", "poor relative", "family member"),
            "abortion": has("abortion", "abort"),
            "smoking": has("smoking", "smoke", "cigarette", "cigarettes", "vape", "vaping", "tobacco", "shisha"),
            "domestic_abuse": bool(
                re.search(r"\b(?:hit|hits|hitting|beat|beats|beating|abuse|abusing|strike|striking)\b.{0,20}\b(?:wife|husband|spouse|partner)\b", text)
            ),
            "working_dog": has("guard dog", "hunting dog", "watchdog", "sheepdog", "farm dog", "police dog"),
            "scholarly_disagreement": False,
        }
        attributes["software_purpose"] = self._software_purpose(text, mentions, primary)
        attributes["interest_calculation_only"] = (
            attributes["software_purpose"] == "interest"
            and has("calculate", "calculates", "calculating", "calculator", "compute", "formula", "spreadsheet")
            and not has("process loans", "lending platform", "issue loans")
        ) or (
            has("calculate interest", "calculates interest", "calculating interest", "interest calculator", "interest calculation")
            and not has("lend", "loan out", "issue loan")
        )
        attributes["bank_role"] = self._bank_role(text)
        if mode in {Role.SELLING, Role.BUYING, Role.MANUFACTURING, Role.FACILITATING, Role.ENCOURAGING}:
            attributes.setdefault("commercial", True)
        return attributes

    def _refine_domain(self, match: DomainMatch | None, activity: str | None, text: str) -> DomainMatch | None:
        """Prefer finance for financial activity and employment for work questions."""
        if match is None:
            return match
        if match.domain in {"programming", "technology", "food", "business"} and re.search(
            r"\b(?:work|working|job|employed|employment|career|internship|cashier|employee)\b", text
        ):
            return DomainMatch(
                domain="employment",
                topic=None,
                score=match.score + 0.5,
                runner_up=match.domain,
                margin=match.margin,
                matched_terms=[*match.matched_terms, "activity:employment"],
            )
        if activity is None:
            return match
        finance_actions = {"invest", "lend", "borrow", "mortgage", "finance", "trade"}
        if (
            activity in finance_actions
            and match.domain != "finance"
            and match.runner_up == "finance"
            and match.margin <= 0.6
        ):
            topic = "investment" if activity in {"invest", "trade"} else "loans"
            return DomainMatch(
                domain="finance",
                topic=topic,
                score=match.score + 0.5,
                runner_up=match.domain,
                margin=match.margin,
                matched_terms=[*match.matched_terms, f"activity:{activity}"],
            )
        return match

    def _software_purpose(self, text: str, mentions: list[EntityMention], primary: EntityMention | None) -> str | None:
        ids = {m.canonical for m in mentions}
        if "gambling_app" in ids or "sports_betting" in ids or "casino" in ids:
            return "gambling"
        if "fraud_app" in ids or "phishing_kit" in ids:
            return "fraud"
        if "security_scanner" in ids:
            return "security"
        if "ecommerce_platform" in ids or "payment_gateway" in ids:
            return "ecommerce"
        if re.search(r"\b(?:gambling|betting|casino)\b", text) and re.search(r"\b(?:app|application|software|platform|system|website)\b", text):
            return "gambling"
        if re.search(r"\b(?:fraud|scam|phishing)\b", text) and re.search(r"\b(?:app|application|software|platform|system|website)\b", text):
            return "fraud"
        if re.search(r"\b(?:security|vulnerability|scanner|pentest|malware)\b", text) and re.search(r"\b(?:app|application|software|tool|scanner)\b", text):
            return "security"
        if re.search(r"\b(?:e-?commerce|online shop|marketplace|payment gateway)\b", text):
            return "ecommerce"
        if re.search(r"\b(?:calculate|calculates|calculator|calculating|compute|computes)\b.{0,20}\binterest\b|\binterest\b.{0,20}\b(?:calculator|calculation)\b", text):
            return "interest"
        if re.search(r"\b(?:process loans|loan processing|lending platform|credit scoring)\b", text):
            return "riba_processing"
        if re.search(r"\b(?:education|learning|teaching|school)\b", text) and re.search(r"\b(?:app|software|platform)\b", text):
            return "education"
        return None

    def _bank_role(self, text: str) -> str | None:
        if not re.search(r"\bbank\b", text):
            return None
        direct = ("teller", "loan officer", "credit analyst", "underwriter", "mortgage advisor", "lending", "interest rate")
        incidental = ("software", "developer", "programmer", "it support", "cleaner", "cleaning", "security guard", "cook", "driver", "receptionist", "data entry")
        if any(term in text for term in direct):
            return "direct"
        if any(term in text for term in incidental):
            return "incidental"
        return None

    def _drop_information(self, scenario: Scenario, key: str) -> None:
        scenario.ambiguity = [flag for flag in scenario.ambiguity if flag != key]
        scenario.missing_information = [item for item in scenario.missing_information if item.key != key]

    def _add_food_information_gaps(self, scenario: Scenario, mentions: list[EntityMention]) -> None:
        ids = {m.canonical for m in mentions}
        if "food" not in (scenario.domain,):
            return
        meat_like = ids & {"meat", "chicken", "beef", "lamb", "poultry", "gelatin", "gelatin_capsule", "rennet", "animal_rennet", "collagen", "emulsifier", "e_number"}
        keys = {item.key for item in scenario.missing_information}
        sourcing_markers = ("restaurant", "butcher", "supplier", "certif", "slaughter", "bought", "shop", "takeaway", "takeout", "fast food", "imported", "disclose", "unknown")
        needs_sourcing = any(marker in scenario.normalized for marker in sourcing_markers)
        if meat_like and "slaughter_method" not in keys and not scenario.attributes.get("disclosed") and (needs_sourcing or "gelatin" in ids or "gelatin_capsule" in ids):
            scenario.missing_information.append(
                MissingInformation(
                    "slaughter_method",
                    "Is the meat or animal-derived ingredient certified halal, and how was the animal slaughtered?",
                    ["food.slaughter", "food.certification"],
                )
            )
            if "slaughter_method" not in scenario.ambiguity:
                scenario.ambiguity.append("slaughter_method")
        if ({"gelatin", "gelatin_capsule", "collagen", "emulsifier", "e_number"} & ids) and "ingredient_origin" not in keys:
            scenario.missing_information.append(
                MissingInformation(
                    "ingredient_origin",
                    "What is the animal or plant source of this ingredient, and is it certified?",
                    ["food.ingredients"],
                )
            )

    def _attach_disagreement(self, scenario: Scenario, text: str) -> None:
        topics = [f"{scenario.domain}.{scenario.topic}"] if scenario.domain and scenario.topic else []
        records = self.disagreement.for_query(text, topics)
        if records:
            scenario.attributes["scholarly_disagreement"] = True
            scenario.notes.append(
                "Recognised disagreement recorded for: " + ", ".join(record.topic for record in records)
            )
            scenario.attributes["disagreement_topics"] = [record.topic for record in records]

    def _attach_capability(self, scenario: Scenario, text: str) -> None:
        if scenario.attributes.get("capability_only") and not scenario.attributes.get("unauthorized"):
            scenario.notes.append(
                "Capability alone is not intent: the tool's possible uses and the actual intended use are recorded separately."
            )

    def _set_scholarly_context(self, scenario: Scenario) -> None:
        if scenario.domain and scenario.topic:
            consensus = self.consensus.for_topic(f"{scenario.domain}.{scenario.topic}")
            if consensus:
                scenario.attributes["consensus"] = consensus.statement
