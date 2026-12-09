# Permitted-sense rubric

This file is the written test for every entity sense whose result is a permitted
ruling (HALAL or MUBAH). Rules in `quran/data/rules/*.yaml` that decide a permitted
sense must follow this rubric. A query never gets a special case.

## Order of decision

Apply the steps in this order. The first step that fits sets the ruling.

1. **HARAM** — a rule names the act as prohibited.
2. **DISPUTED** — the sources disagree. Do not force HALAL or MUBAH.
3. **INSUFFICIENT_INFORMATION** — a fact needed for the ruling is missing. Do not
   force a permitted ruling.
4. **HALAL** — the act is lawful and has a named positive value: worship,
   hospitality, sharing a meal, family or social ties, animal care, lawful food,
   travel, or ordinary permitted technology.
5. **MUBAH** — the act is lawful but neutral: a personal routine with no named
   positive value and no dedicated rule.

## Applied to current entities

| Sense | Act | Ruling | Rubric step |
| --- | --- | --- | --- |
| `jordan_person` | sharing a meal with a person | HALAL | step 4 (hospitality) |
| `jordan_person` | naming a child | HALAL | step 4 (family ties) |
| `austin_person` | naming a child | HALAL | step 4 (family ties) |
| `turkey_bird` | eating lawful bird meat | HALAL | step 4 (lawful food) |
| `date_fruit` | eating dates | HALAL | step 4 (lawful food) |
| `bat_animal` | keeping or observing | HALAL | step 4 (animal care) |
| `mouse_animal` | keeping or observing | HALAL | step 4 (animal care) |
| `cricket_insect` | keeping or observing | HALAL | step 4 (animal care) |
| `phoenix_bird` | story creature, keeping or speaking of it | HALAL | step 4 (lawful speech) |
| `phoenix_bird` | eating it (hypothetical, no real animal) | NOT_APPLICABLE | no actionable act |
| `cricket_insect` | eating insects | DISPUTED | step 2 (schools disagree) |
| `pig` | eating pig | HARAM | step 1 (prohibited) |

## Person senses in the ontology

A person sense is an entity whose attributes include `person: true`. This list is
checked by `test_person_sense_inventory` in `quran/tests/domains/test_domains.py`.
Other entities of type `person` (for example `widow` and `orphan`) describe people
but are not homonym person senses.

Entities WITH a person sense:

- `jordan_person` (attribute `person: true`)
- `austin_person` (attribute `person: true`)

Entities WITHOUT a person sense (animal, food, tool, device or place sense only):

- `turkey`, `turkey_bird`, `turkey_country`
- `cricket`, `cricket_insect`, `cricket_sport`
- `bat`, `bat_animal`, `bat_tool`
- `mouse`, `mouse_animal`, `mouse_device`
- `date_fruit`
- `pig`
- `phoenix`, `phoenix_bird`, `phoenix_city`
- `jordan`, `jordan_country`, `jordan_river`
- `austin`, `austin_city`

The animal, food and device senses are decided by the steps above. They are not
person senses and do not use the person-meal rule.
