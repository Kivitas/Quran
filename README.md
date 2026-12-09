# quran — PORK

`quran` is a deterministic, context-aware reasoning library for Islamic rulings. Its engine is
called **PORK** (Predicate-Oriented Religious Knowledge). It is a rule engine, a knowledge graph and
an explanation system — not an AI, not a language model and not a mufti.

> **Important:** this library is a research and engineering artifact. It is not a fatwa service and
> its output is not an authoritative religious ruling. Every result is traceable to the rules and
> references shipped with the package, and unverified references are labelled as such. For real
> religious decisions, consult a qualified scholar.

```python
import quran

checker = quran.PORK()
result = checker.check("Is eating pork permissible?")

print(result.ruling)          # Ruling.HARAM
print(result.explanation)     # why, with the governing rule and evidence status
```

## The `quran` module

The `quran` package is the Python library that ships the engine, the knowledge base and the
reference data. It has no network calls and no model download.

- `quran.PORK` is the checker. It loads the ontology, the rule files and the reference registries.
- `quran.check`, `quran.analyze`, `quran.compare` and `quran.batch` are short helpers around it.
- `quran` reads its data from `quran/data/` (`ontology.yaml` and `rules/*.yaml`).
- `python -m quran` gives the same functions from the command line.

The module returns structured `Result` objects. Each result carries the ruling, the matched rules,
the evidence with its verification status, the missing-information questions and a reasoning trace.

## The P.O.R.K algorithm

PORK means **P.O.R.K: Predicate-Oriented Religious Knowledge**. It is a deterministic algorithm,
not a model. The name describes the four parts of the method:

- **P — Predicate.** Every rule is a named predicate over a reconstructed scenario, for example
  `pork_present() AND internal_consumption()`. A rule is data, not code, and the same rule always
  gives the same result for the same facts.
- **O — Oriented.** The engine is oriented to the context of the question. It first builds a
  scenario: actor, action, object, purpose, mode and conditions. A keyword alone does not decide a
  ruling.
- **R — Religious.** The rules and references come from the shipped Quran, hadith, institutional and
  scholarly registries. Every rule cites registry IDs, and unknown IDs are a validation error. The
  output is an engineering classification, not a fatwa.
- **K — Knowledge.** The ontology is a knowledge graph. Entities, aliases, `IS_A` edges and
  inherited properties let the engine connect a surface word to a concept and its rulings.

The algorithm runs in stages:

1. Normalise the text and find entities and aliases.
2. Classify the mode (performing, discussing, selling, coerced, accidental, and so on).
3. Reconstruct the scenario, its attributes and its missing facts.
4. Match a domain and topic, with a runner-up and a margin.
5. Evaluate candidate rules with three-valued logic (TRUE, FALSE, UNKNOWN).
6. Resolve conflicts by scope, specificity, evidence and priority. Equal-specificity opposites become
   `DISPUTED` instead of a silent guess.
7. Attach the explanation, evidence status and reasoning trace.

The result is deterministic: no sampling, no training data and no probabilistic output.

## Why PORK exists

Most “Islamic chatbots” map a keyword to a label. PORK does not. A sentence is analysed as a
scenario: **who** is doing **what**, to **which object**, **why**, **how**, and in **which mode**
(performing, discussing, teaching, selling, buying, manufacturing, facilitating, encouraging,
preventing, depicting, observing, researching, reporting, accidental, coerced). Only then are rules
evaluated with three-valued logic.

That distinction is the point:

| Input | Classification |
| --- | --- |
| `Is eating pork permissible?` | `HARAM` |
| `I am writing an article about gambling.` | `NOT_APPLICABLE` |
| `I am gambling.` | `HARAM` |
| `I am teaching children why gambling is prohibited.` | `NOT_APPLICABLE` |
| `I was forced to eat pork.` | `NOT_APPLICABLE` |
| `I accidentally ate pork.` | `NOT_APPLICABLE` |
| `Is it permissible to use alcohol-based hand sanitiser?` | `HALAL` (external use) |
| `Is it permissible to eat chicken from a restaurant that does not disclose its slaughtering method?` | `INSUFFICIENT_INFORMATION` |
| `Is music permissible?` | `DISPUTED` |
| `Is it permissible to work for a conventional bank?` | `INSUFFICIENT_INFORMATION` (role not stated) |

When the scenario is missing facts the engine needs, it returns `INSUFFICIENT_INFORMATION` together
with the exact questions that would resolve it. It does not fill gaps with guesses.

## Install

```bash
python -m venv .venv
. .venv/bin/activate
pip install -e ".[dev]"
```

Python 3.10+ and PyYAML are required. No network access, no model download, no API key.

## Quick start

```python
import quran

checker = quran.PORK()

# Full result
result = checker.check("Is charging interest permissible?")
print(result.ruling.value)              # HARAM
print(result.domain, result.topic)      # finance riba
print(result.metrics.overall)           # evidence completeness, not probability
print(result.explain(verbose=True))     # full textual report
print(result.to_json())                 # machine-readable, includes provenance

# Batch
for result in checker.batch_check(["Is pork permissible?", "Is gambling permissible?"]):
    print(result.ruling.value, "—", result.query)

# Compare schools
comparison = checker.compare("Is music permissible?")
print(comparison.consensus.value)
print(comparison.summary)

# Configure and change school
checker.set_madhhab("hanafi")
checker.configure(cache_enabled=False, strict_mode=True)

# Inspect the knowledge base and rules
checker.knowledge.search("pork", limit=5)
checker.get_rules(domain="finance")
checker.explain_rule("FOOD_PORK_HARAM")
checker.diagnostics.report()
```

Convenience functions are also available:

```python
quran.analyze("Is gambling permissible?")
quran.check("Is gambling permissible?")          # just the Ruling
quran.compare("Is music permissible?")           # all schools
quran.batch(["Is pork permissible?", "Is wine permissible?"])
```

## CLI

```bash
python -m quran check "Is eating pork permissible?"
python -m quran check "Is gambling permissible?" --json
python -m quran analyze "I am writing an article about gambling." --verbosity 2
python -m quran compare "Is music permissible?" --all-schools
python -m quran rules validate
python -m quran rules list --domain finance
python -m quran rules show FOOD_PORK_HARAM
python -m quran knowledge search pork
python -m quran knowledge topics
python -m quran diagnostics
python -m quran truth-tables AND
python -m quran version
```

The installed console script is `quran`. Exit codes: `0` success, `2` invalid input or unknown
rule/entity.

## Architecture

```
quran/
├── truth.py              three-valued truth primitives (TRUE / FALSE / UNKNOWN)
├── types.py              Ruling, Scenario, Result, Evidence, Metrics
├── logic/                expression DSL, parser, evaluator, dependencies, inference
├── language/             normalisation, tokenisation, negation, conditions, intent, quotations
├── knowledge/            ontology, graph, relationships, indexing, search, validation
├── jurisprudence/        rules, evidence, madhhabs, qiyas, istihsan, maslahah, darurah, urf
├── sources/              Quran, hadith, institutional and scholarly reference registries
├── domains/              25 domain definitions with topics and keywords
├── pork/                 the engine: pipeline, analyzer, predicates, inference, resolver, cache
├── explanations/         text, Markdown and JSON renderers; diagnostics
├── integrations/         CLI and JSON/Python helpers
├── data/                 ontology.yaml and rules/*.yaml
└── tests/                unit, integration, domain, adversarial and regression tests
```

### Pipeline

1. **Validation** — reject empty or non-text input.
2. **Normalisation** — case folding, whitespace, orthography (including Arabic), abbreviations.
3. **Tokenisation and lemmatisation** — words, numbers, dates, money, URLs, Arabic script.
4. **Entity recognition** — graph aliases, multilingual canonical terms, ontology mentions.
5. **Semantic roles and conditions** — actor, object, purpose, conditionals, temporal profile.
6. **Negation and attribution** — what is negated, what a quoted speaker claims.
7. **Intent and mode** — the 16 activity modes above, including coercion and accident.
8. **Scenario reconstruction** — attributes, ambiguities and missing-information questions.
9. **Domain and topic matching** — scored, with runner-up and margin recorded.
10. **Rule inference** — domain-general and domain-specific candidates, forward and backward
    chaining, predicate evaluation under three-valued logic.
11. **Conflict resolution** — override scope, specificity, evidence verification, source tier and
    priority. Equal-specificity opposites become `DISPUTED` instead of a silent guess.
12. **Explanation** — governing rule, alternatives, conflicts, evidence, trace and metrics.

### Rules

Rules live in `quran/data/rules/*.yaml` and use a small functional DSL:

```yaml
- id: FOOD_PORK_HARAM
  domain: food
  topic: pork
  ruling: HARAM
  when: 'domain_is("food") AND pork_present() AND internal_consumption()'
  description: Eating pork or pork-derived food is prohibited.
  priority: 500
  scope: specific
  evidence: [q2_173, q5_3, h_halal_clear]
  confidence_level: HIGH
```

Infix `AND`, `OR`, `NOT`, `XOR`, `IMPLIES` and parentheses are supported, as is the prefix form
`AND(a, b)`. `scope` is `general`, `specific` or `override`. Override rules are used sparingly:
necessity, coercion, accident, and situations where a stated fact overrules a general rule. Priority
is a tie-breaker, not a claim of religious superiority.

Adding a rule at runtime:

```python
checker.register_rule({
    "id": "MY_LOCAL_RULE",
    "domain": "food",
    "topic": "local",
    "ruling": "INSUFFICIENT_INFORMATION",
    "when": 'entity_matches("gelatin") AND NOT disclosure_known()',
    "description": "Local policy: ask for the source before ruling.",
    "priority": 700,
    "scope": "override",
})
```

### Knowledge graph

`quran/data/ontology.yaml` contains 300+ entities and 200+ relations: `IS_A`, `PART_OF`,
`CONTAINS`, `DERIVED_FROM`, `FACILITATES`, `USED_FOR`, `CAUSES`, `REQUIRES`, `CONTRADICTS` and
`RELATED_TO`. Entity aliases drive recognition; properties (`prohibited_substance`, `intoxicant`,
`animal_origin`, ...) are inherited along `IS_A` edges.

```python
graph = checker.knowledge.graph
graph.is_a("pork", "meat")            # True
graph.ancestors("pork")               # ['meat']
graph.shortest_path("pork", "meat")   # [Edge(...)]
```

### Evidence and honesty

Every rule may cite registry IDs such as `q2_173`, `h_intentions`, `inst_iifa` or `pos_*`. The
resolver attaches the citation text, reference, URI (for Quran verses) and a `verified` flag.
Institutional and scholarly summaries are **unverified** by default. Unknown IDs are a validation
error, so a rule cannot silently cite something that does not exist.

The `metrics.overall` score measures **evidence completeness of the engine's inputs**, not the
probability that a ruling is correct. It is never presented as a confidence in the religious truth
of the answer.

## Madhhabs

Five identifiers are recognised: `hanafi`, `maliki`, `shafii`, `hanbali`, `jafari`, plus `general`.
Rules may be tagged with one or more schools; `general` rules apply everywhere. `compare()` runs the
same scenario under each school and preserves differences instead of averaging them.

## Tests

```bash
pytest
ruff check quran
mypy quran
```

The suite covers truth tables, parsing, language analysis, graph traversal, jurisprudence
utilities, the public API, CLI, serialization, domain coverage and adversarial context cases
(negation, teaching, fiction, observation, coercion, accident, quotations and insufficient facts).

## Limitations

- Coverage is finite. New products, technologies and local customs may not be represented.
- The ontology and rules are an engineering model of widely reported positions, not a substitute
  for primary texts or a scholar's reasoning.
- Some questions remain `DISPUTED` or `INSUFFICIENT_INFORMATION` by design.
- There is no natural-language generation model: explanations are assembled from the actual
  matched rules, evidence and missing-information records.
- Arabic support is orthographic and lexical; it is not a full Arabic grammar analyser.

## Validation

The engine checks its own data. Run:

```bash
python -m quran rules validate
```

Or call `checker.validate_knowledge_base()`. The report flags duplicate rules, dangling references,
unknown entities used in `entity_matches(...)` and unverified evidence. The bundled rule set
passes with no errors.

## License

MIT. Copyright (c) 2026 Kivitas. See [LICENSE](LICENSE).

Repository: github.com/kivitas
