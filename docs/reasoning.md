# Reasoning model

This document explains how a sentence becomes a classification and why similar sentences receive
different answers.

## Scenario reconstruction

The analyser records:

- **domain / topic** — best-scoring domain, runner-up and margin.
- **mode** — one of `performing`, `discussing`, `teaching`, `selling`, `buying`, `manufacturing`,
  `facilitating`, `encouraging`, `preventing`, `depicting`, `observing`, `researching`, `reporting`,
  `accidental`, `coerced`, `other_actor`, `asking`, `not_doing`.
- **actor** — self, other or unspecified.
- **action / object / purpose** — the predicate, its target and the stated goal.
- **attributes** — contextual facts such as external use, medical necessity, disclosure, coercion,
  fiction, authorisation, travel, prayer delay and so on.
- **ambiguity / missing information** — the facts required to move from a conditional answer to a
  definite one.

## Predicates, not keywords

A rule is a logical expression over predicates. For example:

```yaml
when: 'domain_is("food") AND pork_present() AND internal_consumption()'
```

`internal_consumption()` is false when the mode is `not_doing` or `depicting`, or when the action is
negated. That is why “I do not eat pork” and “a character eats pork in my novel” do not trigger the
prohibition rule, while “I am eating pork” does.

## Evidence completeness

`Metrics` combines domain confidence, entity coverage, rule evidence, ambiguity and agreement. It is
reported as a level (`HIGH`, `MODERATE`, `LIMITED`, `INSUFFICIENT`) and is explicitly described as a
measure of input completeness, not the probability that a ruling is correct.

## Missing information

Ambiguity rules attach questions to scenarios, for example:

- bank role unknown → “Which role and duties would the bank job involve?”
- meat source unknown → “Is the meat certified halal, and how was the animal slaughtered?”
- gelatin source unknown → “What is the animal source of the gelatin?”

The resolver returns `INSUFFICIENT_INFORMATION` with those questions when no rule can be applied
defensibly. `strict_mode` additionally downgrades winners whose evidence verification is below 50%.

## Disagreement

Recognised differences are not averaged. When rules of equal specificity reach opposing conclusions,
the result is `DISPUTED` and the alternatives are listed with their schools and descriptions.
`compare()` performs the same analysis under each madhhab and reports agreement or the exact split.

## What the engine does not do

- It does not infer a ruling from a keyword alone.
- It does not invent citations. Evidence IDs must resolve or loading fails.
- It does not convert `UNKNOWN` into `HARAM` or `HALAL`.
- It does not claim certainty about disputed matters.
- It does not produce “AI commentary”; explanations are generated from the recorded reasoning.
