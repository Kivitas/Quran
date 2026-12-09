"""Domain-level classifications.

These assert the engine's current rule set, not a universal fatwa.  They exist to
catch regressions in rule coverage and context handling.
"""

from __future__ import annotations

import pytest

from quran.data import load_yaml
from quran.types import Ruling

CASES = [
    ("Is eating pork permissible?", Ruling.HARAM),
    ("Is drinking alcohol permissible?", Ruling.HARAM),
    ("Is gambling permissible?", Ruling.HARAM),
    ("Is charging interest permissible?", Ruling.HARAM),
    ("Is it permissible to take a loan with interest?", Ruling.HARAM),
    ("Is it permissible to buy lottery tickets?", Ruling.HARAM),
    ("Is it permissible to sell alcohol?", Ruling.HARAM),
    ("Is it permissible to buy a house with a mortgage?", Ruling.HARAM),
    ("Is it permissible to watch pornography?", Ruling.HARAM),
    ("Is it permissible to backbite?", Ruling.HARAM),
    ("Is it permissible to hit one's wife?", Ruling.HARAM),
    ("Is it permissible to wear silk for men?", Ruling.HARAM),
    ("Is it permissible to develop software for a gambling platform?", Ruling.HARAM),
    ("I am selling pork.", Ruling.HARAM),
    ("I am gambling.", Ruling.HARAM),
    ("Is music permissible?", Ruling.DISPUTED),
    ("Is it permissible to have a girlfriend?", Ruling.DISPUTED),
    ("Is it permissible to use cryptocurrency?", Ruling.DISPUTED),
    ("Is it permissible to trade forex?", Ruling.DISPUTED),
    ("Is it permissible to celebrate a birthday?", Ruling.DISPUTED),
    ("Is it permissible to shake hands with the opposite gender?", Ruling.DISPUTED),
    ("Is it permissible to use a credit card?", Ruling.DISPUTED),
    ("Is abortion permissible?", Ruling.DISPUTED),
    ("Is smoking permissible?", Ruling.DISPUTED),
    ("Is it permissible to keep a dog?", Ruling.DISPUTED),
    ("Is it permissible to lie to save a life?", Ruling.DISPUTED),
    ("Is it permissible to work as a cashier in a shop that sells alcohol?", Ruling.DISPUTED),
    ("Is it permissible to invest in a company that sells alcohol?", Ruling.DISPUTED),
    ("Is it permissible to invest in a company that sells pork?", Ruling.DISPUTED),
    ("Is it permissible to use alcohol-based hand sanitiser?", Ruling.HALAL),
    ("Is it permissible to marry a cousin?", Ruling.HALAL),
    ("Is it permissible to adopt a child?", Ruling.DISPUTED),
    ("Is it permissible to dye one's hair?", Ruling.HALAL),
    ("Is it permissible to pay taxes?", Ruling.HALAL),
    ("Is it permissible to give zakat to a poor relative?", Ruling.HALAL),
    ("Is adoption permissible?", Ruling.DISPUTED),
    ("Is inheritance obligatory?", Ruling.WAJIB),
    ("Is it permissible to delay paying wages?", Ruling.WAJIB),
    ("Is it permissible to read the Quran in translation?", Ruling.HALAL),
    ("Is it permissible to skip fasting while travelling?", Ruling.HALAL),
    ("Is it permissible to travel to a non-Muslim country?", Ruling.HALAL),
    ("Is programming a cybersecurity scanner permissible?", Ruling.HALAL),
    ("Is it permissible to eat food offered by a non-Muslim?", Ruling.HALAL),
    ("Is it permissible to delay the prayer?", Ruling.MAKRUH),
    ("Is it permissible to fast on Friday alone?", Ruling.MAKRUH),
    ("Is it permissible to prevent someone from gambling?", Ruling.MANDUB),
    ("Is it permissible to eat chicken from a restaurant that does not disclose its slaughtering method?", Ruling.INSUFFICIENT_INFORMATION),
    ("Can I eat gelatin?", Ruling.INSUFFICIENT_INFORMATION),
    ("Is it permissible to wear silk?", Ruling.INSUFFICIENT_INFORMATION),
    ("I accidentally ate something containing an unknown ingredient.", Ruling.INSUFFICIENT_INFORMATION),
    ("I am writing an article about gambling.", Ruling.NOT_APPLICABLE),
    ("I am teaching children why gambling is prohibited.", Ruling.NOT_APPLICABLE),
    ("I am researching the history of alcohol.", Ruling.NOT_APPLICABLE),
    ("I do not eat pork.", Ruling.NOT_APPLICABLE),
    ("I was told not to eat pork.", Ruling.NOT_APPLICABLE),
    ("I was forced to eat pork.", Ruling.NOT_APPLICABLE),
    ("I accidentally ate pork.", Ruling.NOT_APPLICABLE),
    ("I am writing a story where a character drinks alcohol.", Ruling.NOT_APPLICABLE),
    ("My friend says gambling is permissible.", Ruling.NOT_APPLICABLE),
    # Regression: bare substance/action questions across domains
    ("Is harm permissible?", Ruling.HARAM),
    ("Is ddos permissible?", Ruling.HARAM),
    ("Is non-compete permissible?", Ruling.DISPUTED),
    ("Is wudu obligatory?", Ruling.WAJIB),
    ("Is caring for orphans obligatory?", Ruling.WAJIB),
    ("Is renting permissible?", Ruling.MUBAH),
    ("Is justice permissible?", Ruling.WAJIB),
    # Alias/phrasing regression cases
    ("Is non compete permissible?", Ruling.DISPUTED),
    ("Is ride hailing permissible?", Ruling.HALAL),
    ("Is widow permissible?", Ruling.MANDUB),
    ("Is night prayer permissible?", Ruling.MANDUB),
    # Mixed-domain / negation edge cases
    ("Is it permissible to eat pork and drink alcohol?", Ruling.HARAM),
    ("Is watching a movie with alcohol permissible?", Ruling.NOT_APPLICABLE),
    ("I do not eat pork or drink alcohol.", Ruling.NOT_APPLICABLE),
    ("Is it permissible to avoid pork and alcohol?", Ruling.NOT_APPLICABLE),
    ("Is it permissible to sell pork and not sell alcohol?", Ruling.HARAM),
    ("It is not permissible to eat pork and drink alcohol.", Ruling.NOT_APPLICABLE),
    # Ambiguous homonyms: disambiguate by context
    ("Is sitting by the bank of a river permissible?", Ruling.HALAL),
    ("Is interest in science permissible?", Ruling.HALAL),
    ("Is it permissible to eat a date?", Ruling.HALAL),
    ("Is it permissible to eat dates?", Ruling.HALAL),
    ("Is dating permissible?", Ruling.DISPUTED),
    ("Is it permissible to eat pig?", Ruling.HARAM),
    # Homonyms resolved by context: bat (animal vs sports tool)
    ("Is it permissible to use a bat?", Ruling.HALAL),
    ("Is it permissible to play with a bat?", Ruling.HALAL),
    ("Is it permissible to keep a bat?", Ruling.HALAL),
    ("Is a bat permissible?", Ruling.DISPUTED),
    # Homonyms resolved by context: mouse (animal vs computer device)
    ("Is it permissible to use a mouse?", Ruling.HALAL),
    ("Is it permissible to click with a mouse?", Ruling.HALAL),
    ("Is it permissible to keep a mouse?", Ruling.HALAL),
    ("Is a mouse permissible?", Ruling.DISPUTED),
    ("Is it permissible to keep a mouse as a pet?", Ruling.HALAL),
    # Homonyms resolved by context: cricket (insect vs sport)
    ("Is it permissible to eat a cricket?", Ruling.DISPUTED),
    ("Is it permissible to keep a cricket?", Ruling.HALAL),
    ("Is it permissible to play cricket?", Ruling.HALAL),
    ("Is a cricket permissible?", Ruling.DISPUTED),
    # Homonyms resolved by context: turkey (bird vs country)
    ("Is it permissible to eat turkey?", Ruling.HALAL),
    ("Is it permissible to visit Turkey?", Ruling.HALAL),
    ("Is turkey permissible?", Ruling.DISPUTED),
    # More food/travel phrasing
    ("Is it permissible to eat insects?", Ruling.DISPUTED),
    ("Is it permissible to keep an insect as a pet?", Ruling.HALAL),
    ("Is it permissible to visit a non-Muslim country?", Ruling.HALAL),
    # Homonyms resolved by context: Jordan (country vs person vs river)
    ("Is it permissible to visit Jordan?", Ruling.HALAL),
    ("Is Jordan permissible?", Ruling.DISPUTED),
    ("Is it permissible to swim in the Jordan River?", Ruling.HALAL),
    ("Is it permissible to eat with a Jordanian?", Ruling.HALAL),
    ("Is it permissible to name my son Jordan?", Ruling.HALAL),
    # Austin: city vs person
    ("Is it permissible to visit Austin?", Ruling.HALAL),
    ("Is it permissible to name my son Austin?", Ruling.HALAL),
    ("Is it permissible to marry Austin?", Ruling.HALAL),
    ("Is Austin permissible?", Ruling.DISPUTED),
    # Phoenix: city vs mythical bird
    ("Is it permissible to visit Phoenix?", Ruling.HALAL),
    ("Is it permissible to keep a phoenix?", Ruling.HALAL),
    ("Is it permissible to eat a phoenix?", Ruling.NOT_APPLICABLE),
    ("Is Phoenix permissible?", Ruling.DISPUTED),
    # Entity list must not repeat an entity
    ("Is it permissible to keep a dog as a pet?", Ruling.DISPUTED),
]


# Each entry asserts the exact sense entity and the exact ruling for that sense.
SENSE_CASES = [
    ("Is it permissible to use a bat?", "bat_tool", Ruling.HALAL),
    ("Is it permissible to keep a bat?", "bat_animal", Ruling.HALAL),
    ("Is a bat permissible?", "bat", Ruling.DISPUTED),
    ("Is it permissible to use a mouse?", "mouse_device", Ruling.HALAL),
    ("Is it permissible to keep a mouse?", "mouse_animal", Ruling.HALAL),
    ("Is it permissible to keep a mouse as a pet?", "mouse_animal", Ruling.HALAL),
    ("Is a mouse permissible?", "mouse", Ruling.DISPUTED),
    ("Is it permissible to eat a cricket?", "cricket_insect", Ruling.DISPUTED),
    ("Is it permissible to keep a cricket?", "cricket_insect", Ruling.HALAL),
    ("Is it permissible to play cricket?", "cricket_sport", Ruling.HALAL),
    ("Is a cricket permissible?", "cricket", Ruling.DISPUTED),
    ("Is it permissible to eat turkey?", "turkey_bird", Ruling.HALAL),
    ("Is it permissible to visit Turkey?", "turkey_country", Ruling.HALAL),
    ("Is turkey permissible?", "turkey", Ruling.DISPUTED),
    ("Is it permissible to eat insects?", "cricket_insect", Ruling.DISPUTED),
    ("Is it permissible to eat a date?", "date_fruit", Ruling.HALAL),
    ("Is it permissible to eat dates?", "date_fruit", Ruling.HALAL),
    ("Is it permissible to visit Jordan?", "jordan_country", Ruling.HALAL),
    ("Is Jordan permissible?", "jordan", Ruling.DISPUTED),
    ("Is it permissible to swim in the Jordan River?", "jordan_river", Ruling.HALAL),
    ("Is it permissible to eat with a Jordanian?", "jordan_person", Ruling.HALAL),
    ("Is it permissible to visit Austin?", "austin_city", Ruling.HALAL),
    ("Is it permissible to name my son Austin?", "austin_person", Ruling.HALAL),
    ("Is Austin permissible?", "austin", Ruling.DISPUTED),
    ("Is it permissible to visit Phoenix?", "phoenix_city", Ruling.HALAL),
    ("Is it permissible to keep a phoenix?", "phoenix_bird", Ruling.HALAL),
    ("Is it permissible to eat a phoenix?", "phoenix_bird", Ruling.NOT_APPLICABLE),
    ("Is Phoenix permissible?", "phoenix", Ruling.DISPUTED),
    ("Is it permissible to keep a dog as a pet?", "pets", Ruling.DISPUTED),
]


@pytest.mark.parametrize(("query", "expected"), CASES)
def test_domain_case(checker, query, expected):
    result = checker.check(query)
    assert result.ruling is expected, f"{query}: got {result.ruling} from {[r.rule_id for r in result.matched_rules]}"


@pytest.mark.parametrize(("query", "expected"), CASES)
def test_domain_case_has_explanation(checker, query, expected):
    assert checker.check(query).explanation


@pytest.mark.parametrize(("query", "entity", "expected"), SENSE_CASES)
def test_homonym_sense(checker, query, entity, expected):
    result = checker.check(query)
    entities = {m.canonical for m in result.scenario.entities}
    assert entity in entities, f"{query}: expected entity {entity}, got {sorted(entities)}"
    assert result.ruling is expected, f"{query}: got {result.ruling} for {entity}"


@pytest.mark.parametrize(
    "query",
    [
        "Is it permissible to keep a dog as a pet?",
        "Is it permissible to keep a dog?",
        "Is it permissible to keep a cat as a pet?",
    ],
)
def test_entity_list_is_deduplicated(checker, query):
    result = checker.check(query)
    canonicals = [m.canonical for m in result.scenario.entities]
    assert len(canonicals) == len(set(canonicals)), f"{query}: repeated entity in {canonicals}"
    assert canonicals.count("pets") <= 1


def test_dog_as_pet_has_one_pets_mention(checker):
    result = checker.check("Is it permissible to keep a dog as a pet?")
    canonicals = [m.canonical for m in result.scenario.entities]
    assert canonicals.count("pets") == 1, canonicals
    assert result.ruling is Ruling.DISPUTED


def test_person_meal_ruling_traces_to_rubric(checker):
    result = checker.check("Is it permissible to eat with a Jordanian?")
    assert result.ruling is Ruling.HALAL
    assert any(r.rule_id == "REL_PERSON_MEAL_HALAL" for r in result.matched_rules)


PERSON_SENSE_IDS = {"jordan_person", "austin_person"}
NO_PERSON_SENSE_IDS = {
    "turkey",
    "turkey_bird",
    "turkey_country",
    "cricket",
    "cricket_insect",
    "cricket_sport",
    "bat",
    "bat_animal",
    "bat_tool",
    "mouse",
    "mouse_animal",
    "mouse_device",
    "date_fruit",
    "pig",
    "phoenix",
    "phoenix_bird",
    "phoenix_city",
    "jordan",
    "jordan_country",
    "jordan_river",
    "austin",
    "austin_city",
}


def test_person_sense_inventory():
    entities = {e["id"]: e for e in load_yaml("ontology.yaml")["entities"]}
    with_person = {
        eid
        for eid, entity in entities.items()
        if (entity.get("attributes") or {}).get("person") is True
    }
    assert with_person == PERSON_SENSE_IDS
    for eid in NO_PERSON_SENSE_IDS:
        assert eid in entities, f"{eid} is missing from the ontology"
        assert eid not in with_person, f"{eid} unexpectedly has a person sense"


def test_date_query_maps_to_date_fruit(checker):
    result = checker.check("Is it permissible to eat a date?")
    assert [m.canonical for m in result.scenario.entities] == ["date_fruit"]
    assert result.ruling is Ruling.HALAL
    assert any(r.rule_id == "FOOD_DATE_FRUIT_HALAL" for r in result.matched_rules)
