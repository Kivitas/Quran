# Rule authoring

## File layout

Rules are YAML documents under `quran/data/rules/`, one file per domain:

```yaml
version: 1
rules:
  - id: DOMAIN_TOPIC_RULING
    domain: food
    topic: pork
    ruling: HARAM
    when: 'domain_is("food") AND pork_present() AND internal_consumption()'
    description: One or two sentences shown to users.
    interpretation: Optional longer note.
    priority: 500
    scope: specific
    evidence: [q2_173, q5_3]
    confidence_level: HIGH
    ontology_refs: [pork, pig, lard]
```

Required fields: `id`, `domain`, `ruling`, `when`. `id` must be `UPPER_SNAKE_CASE`. `ruling` must be
one of the `Ruling` values. `scope` is `general`, `specific` or `override`.

## Expression language

Infix operators, in precedence order:

1. `NOT`
2. `AND`, `XOR`
3. `OR`
4. `IMPLIES` (right-associative)

Parentheses group. Function-call syntax remains available: `AND(a, b)`, `NOT(pork_present())`.
Predicates are case-sensitive and validated against the predicate library.

## Writing a good rule

- Put the scope in the expression (`domain_is`, `topic_is`) rather than relying on the file name.
- Add a `NOT mode_in(...)` guard when the ruling applies only to direct performance.
- Prefer one rule per distinct scenario over one broad rule with many exceptions.
- Use `override` only for necessity, coercion, accident or an explicitly stated fact that must
  supersede a general rule.
- Cite at least one registry id when possible. Never invent an id.
- Mark institutional or scholarly summaries as unverified unless the registry says otherwise.

## Testing a rule

```bash
python -m quran rules validate
python -m quran rules show MY_RULE
python -m quran analyze "the scenario that should trigger it" --verbosity 3
```

Unit tests in `quran/tests/domains/` and `quran/tests/adversarial/` show the expected style.

## Validation

`python -m quran rules validate` and `checker.validate_knowledge_base()` run the bundled checker.
It reports duplicate rule ids, missing rulings or evidence, dangling `ontology_refs`, unknown
entities used in `entity_matches("...")` and circular rule dependencies. The bundled rule set
passes with no errors.
