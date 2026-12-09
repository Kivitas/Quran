# API reference

## `quran.PORK`

```python
PORK(madhhab="general", **options)
```

Options are fields of `quran.config.Config` (`strict_mode`, `cache_enabled`, `default_verbosity`,
`allow_unverified_rules`, `allow_user_rules`, `language`, ...). Unknown options raise `TypeError`.

### Analysis

| Method | Returns | Notes |
| --- | --- | --- |
| `check(query, verbosity=None)` | `Result` | Deterministic; cached by default |
| `check_detailed(query, verbosity=2)` | `Result` | Full trace |
| `batch_check(queries, verbosity=None)` | `list[Result]` | One result per query |
| `compare(query, madhhabs=None)` | `ComparisonResult` | Per-school results, consensus, agreement |

### Configuration

| Method | Notes |
| --- | --- |
| `set_madhhab(name)` | Accepts aliases; clears the cache |
| `configure(**options)` | Returns the engine; clears the cache |
| `register_rule(data, replace=False)` | Adds a user rule and rebuilds the index |
| `remove_rule(rule_id)` | Removes only user-defined rules |
| `explain_rule(rule_id)` | Rule dictionary |
| `get_rules(**filters)` | `Rule` objects filtered by domain/topic/etc. |
| `validate_knowledge_base()` | Combined validation report |
| `capabilities()` | Languages, predicates, stages, madhhabs |

### Sub-systems

`knowledge`, `rules`, `domains`, `analyzer` (`parser`), `pipeline`, `cache`, `diagnostics`,
`logic`, `jurisprudence`, `sources`, `context` (last scenario context).

## `Result`

| Member | Description |
| --- | --- |
| `ruling` | `Ruling` enum |
| `domain`, `topic`, `madhhab` | Best-scoring domain and school |
| `explanation` | Short generated explanation |
| `matched_rules` | Applied rules with rulings and specificity |
| `alternatives`, `conflicts` | Competing rules and how they were resolved |
| `evidence` | Citations with `verified` flags and URIs |
| `missing_information` | Questions required for a definite answer |
| `metrics` | Evidence completeness |
| `context` | Reconstructed scenario summary |
| `conditions`, `related_concepts`, `disclaimers` | Supporting detail |
| `to_text()`, `to_markdown()`, `to_json()`, `to_dict()` | Renderers |
| `explain(verbose=False)`, `explain_rules()`, `explain_conflicts()`, `explain_evidence()` | Focused renderers |

## `ComparisonResult`

`query`, `results` (school → `Result`), `consensus`, `agreement`, `summary`, `to_text()`,
`to_json()`, `to_dict()`.

## Convenience functions

`quran.analyze`, `quran.check`, `quran.compare`, `quran.batch`.

## Integrations

`quran.integrations.json`: `result_to_json`, `write_result`, `read_json`, `export_rules`, `import_rules`.

`quran.integrations.python`: `quick`, `explain`, `results_table`.

## Exceptions

`QuranError` is the base. Specific errors include `InputValidationError`, `ParseError`,
`RuleValidationError`, `RuleConflictError`, `RuleNotFoundError`, `MadhhabNotFoundError`,
`KnowledgeGraphError`, `KnowledgeBaseError`, `SerializationError` and `ConfigurationError`.
