"""Language analysis: normalisation, negation, intent, conditions, quotations."""

from __future__ import annotations

import pytest

from quran.language.ambiguity import detect_ambiguities
from quran.language.conditions import analyze_conditions
from quran.language.intent import Role, classify_mode, detect_actor
from quran.language.lemmatizer import lemmatize
from quran.language.multilingual import canonicalize_terms
from quran.language.negation import detect_negation
from quran.language.normalizer import detect_language, normalize
from quran.language.parser import parse
from quran.language.quotations import extract_quotations
from quran.language.tokenizer import TokenKind, tokenize


def test_normalize_lowercases_and_preserves_language():
    result = normalize("Is it PERMISSIBLE to eat pork?")
    assert result.normalized == "is it permissible to eat pork?"
    assert result.language == "en"


def test_normalize_keeps_negated_contraction():
    result = normalize("I don't eat pork.")
    assert result.normalized == "i don't eat pork."


def test_detect_arabic():
    assert detect_language("هل أكل لحم الخنزير حرام؟") == "ar"


def test_tokenizer_classifies_tokens():
    tokens = tokenize("Pay 12.50 on 2026-01-01 or email a@b.com")
    kinds = {token.kind for token in tokens}
    assert TokenKind.NUMBER in kinds
    assert TokenKind.DATE in kinds
    assert TokenKind.EMAIL in kinds


def test_tokenizer_keeps_hashtags():
    tokens = tokenize("This is #halal food")
    assert any(token.kind is TokenKind.HASHTAG for token in tokens)


@pytest.mark.parametrize(
    ("word", "expected"),
    [("eating", "eat"), ("bought", "buy"), ("prayers", "prayer"), ("children", "child")],
)
def test_lemmatizer(word, expected):
    assert lemmatize(word) == expected


def test_negation_marks_action_scope():
    info = detect_negation("I do not eat pork.")
    assert info.negated is True
    assert info.target == "action"
    assert "eat" in info.scope


def test_negation_attributed_instruction():
    info = detect_negation("I was told not to eat pork.")
    assert info.negated is True


def test_double_negation_detected():
    info = detect_negation("It is not impermissible to eat it.")
    assert info.double_negation is True


@pytest.mark.parametrize(
    ("text", "role"),
    [
        ("I am writing an article about gambling.", Role.DISCUSSING),
        ("I am teaching a class about gambling.", Role.TEACHING),
        ("I am selling alcohol.", Role.SELLING),
        ("I am researching the history of alcohol.", Role.RESEARCHING),
        ("My friend says gambling is permissible.", Role.REPORTING),
        ("I was forced to eat pork.", Role.COERCED),
        ("I accidentally ate pork.", Role.ACCIDENTAL),
        ("I am writing a story where a character drinks alcohol.", Role.DEPICTING),
        ("I am watching a movie about gambling.", Role.OBSERVING),
        ("I am preventing my friend from gambling.", Role.PREVENTING),
    ],
)
def test_mode_classification(text, role):
    assert classify_mode(text, question=False).role is role


def test_actor_detection():
    actor, kind = detect_actor("I am selling pork.")
    assert kind == "self"
    actor, kind = detect_actor("My brother is selling pork.")
    assert kind == "other"


def test_parser_splits_sentences_and_clauses():
    document = parse("I eat halal food. I do not drink alcohol.")
    assert len(document.sentences) == 2
    assert document.tokens


def test_conditional_analysis():
    analysis = analyze_conditions("If I travel, can I skip fasting?")
    assert analysis.has_conditionals is True
    assert analysis.conditions[0].antecedent == "I travel"


def test_quotation_attribution():
    analysis = extract_quotations('My friend said "gambling is fine".')
    assert analysis.has_quotation is True
    assert analysis.claims[0].speaker == "third_party"


def test_multilingual_canonicalisation():
    analysis = canonicalize_terms("Is bier haram?", "nl")
    assert analysis.language == "nl"


def test_ambiguity_flags_unknown_ingredients():
    flags = detect_ambiguities("Is gelatin with unknown ingredients permissible?")
    assert "undisclosed_ingredients" in flags.flags


def test_ambiguity_asks_for_gambling_involvement():
    flags = detect_ambiguities("Is gambling permissible?")
    assert "gambling_involvement" in flags.flags
