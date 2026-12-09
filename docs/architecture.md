# Architecture

PORK is organised as a deterministic pipeline over four layers: language, knowledge, jurisprudence
and explanation. No layer calls an external service or a probabilistic model.

## Layers

### 1. Language (`quran/language/`)

| Module | Responsibility |
| --- | --- |
| `normalizer.py` | Case folding, whitespace, punctuation, Arabic orthography, abbreviations |
| `tokenizer.py` | Words, numbers, money, dates, URLs, emails, hashtags, Arabic tokens |
| `lemmatizer.py` | Light English lemmatisation |
| `parser.py` | Sentences, clauses and documents |
| `grammar.py` | Word classes, auxiliaries, noun phrases |
| `dependency.py` | Lightweight dependency relations |
| `negation.py` | Negation cues, scope and target (action vs ruling) |
| `conditions.py` | Conditional frames and hypothetical detection |
| `temporal.py` | Tense, repetition, completion, ongoing state |
| `intent.py` | 16 activity modes and actor detection |
| `entities.py` | Graph-backed entity recognition |
| `quotations.py` | Quoted claims and their attribution |
| `ambiguity.py` | Ambiguity flags and missing-information questions |
| `multilingual.py` | Lexical canonicalisation for Arabic and Dutch |

### 2. Knowledge (`quran/knowledge/`)

`ontology.yaml` defines entities, attributes and relations. `KnowledgeGraph` provides traversal
(`ancestors`, `descendants`, `shortest_path`, `targets`), property inheritance along `IS_A` and
validation. `search` ranks exact ids above prefixes and aliases. A domain taxonomy adds topics and
keywords.

### 3. Jurisprudence (`quran/jurisprudence/`)

`Rule` parses a YAML document into a typed object with a parsed expression, evidence, scope,
specificity and precedence. `RuleSet` loads, validates, clones, exports and mutates rules.
`EvidenceResolver` joins citations to the source registries. Other modules model qiyas, istihsan,
maslahah, darurah, urf, consensus and disagreement; the engine uses them as supporting analyses,
not as opaque verdicts.

### 4. Engine (`quran/pork/`)

- `pipeline.py` — the 12 stages and the shared `PipelineState`.
- `analyzer.py` — turns text into a `Scenario` (domain, topic, mode, roles, attributes, gaps).
- `evaluator.py` — the predicate library (`domain_is`, `mode_in`, `entity_matches`,
  `internal_consumption`, `necessity_established`, ...).
- `inference.py` — applies rules, records `AppliedRule`s, supports forward/backward chaining.
- `resolver.py` — selects a winner, reports alternatives and preserves genuine disagreement.
- `optimizer.py` — domain index, LRU cache and query planner.
- `scoring.py` — evidence-completeness metrics.
- `reasoning_trace.py` — structured trace entries.

### 5. Explanation (`quran/explanations/`)

Text, Markdown and JSON renderers plus diagnostics. Explanations are assembled only from stored
result data: matched rules, conflicts, evidence, metrics and missing-information records.

## Determinism

- Rule order is stable: specificity, priority, then id.
- The cache key includes the normalised query, madhhab, verbosity, strictness, language and rule
  version.
- No random sampling, no temperature, no model.
- `check()` on the same query with the same configuration returns the same classification and
  explanation.

## Three-valued logic

Every predicate returns `TRUE`, `FALSE` or `UNKNOWN`. `UNKNOWN` propagates through `NOT`; `AND`
returns `FALSE` if any operand is `FALSE`, otherwise `UNKNOWN` if any operand is `UNKNOWN`. This is
why an unstated fact does not accidentally satisfy a rule: the rule simply does not fire, and the
resolver reports missing information instead of guessing.

## Conflict resolution

1. Rules with scope `override` outrank ordinary rules.
2. Among candidates, compare specificity (predicate count and arguments), evidence verification,
   source tier and priority.
3. If two opposing conclusions have equal specificity and neither is an override, return
   `DISPUTED` and list both rules.
4. If no rule applies, return `INSUFFICIENT_INFORMATION` when facts are missing, otherwise
   `UNKNOWN`.
