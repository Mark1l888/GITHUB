# Acceptance Claim Options — descriptive vs inferential validity

**No option selected. All options require owner authorization before any new confirmatory computation.**

## 1. What the frozen band actually establishes

The frozen band `[l ± 1.96√(l(1−l)/N)]` at N=10,000 is a **non-rejection region**
for the sharp hypothesis `coverage = l`. Falling inside it means only: "this
sample frequency would not be rejected at ≈5% under exact nominal coverage."

It does **not** establish:

* equivalence to nominal;
* absence of material undercoverage or overcoverage;
* acceptable accuracy;
* validity across DGPs;
* validity of the method family;
* statistical validity of AC-11.

The frozen preregistration §10 says this explicitly: cell-level coverage vs the
fixed band is **reported as diagnostic**; "no 'not rejected → PASS' as proof of
validity"; "false acceptance is not formally controlled by the fixed-band rule;
an equivalence margin (TOST) is an open item … and is not invented here."

Under the band, even an exactly nominal method passes only with probability
≈0.9489/0.9489/0.9503 (90/95/99, exact binomial, with integer-boundary effects),
not 1.0. The band is not a certificate.

## 2. Mode A — Descriptive-only (available now, no new authority needed)

Permitted statements:

* observed covered / total attempts / valid / invalid / invalid fraction;
* empirical coverage and signed deviation from nominal;
* exact Clopper–Pearson binomial interval for empirical coverage;
* whether the observed value falls inside the frozen band;
* which families have descriptive in-band witnesses, with the witness identities.

Required labels: `DESCRIPTIVE_ONLY`, `NOT statistical validity`, and an explicit
statement that invalid intervals remain non-covered in the full denominator.

Not permitted: `PASS` as statistical validity, `method valid`, `AC-11 COMPLETED`
on statistical grounds, equivalence, deployability, or readiness for execution.

Implementation: `remediation/guardrails.py::descriptive_coverage_report()` and
`evaluate_*()` already emit these labels; `acceptance_band()` is exact.

## 3. Mode B — Inferential validity claim (BLOCKED)

Requires, before any new computation:

1. explicit equivalence margins δ₉₀, δ₉₅, δ₉₉ for |coverage − nominal|;
2. one-sided vs two-sided error specification and justified α (and power/β);
3. a stated DGP domain (universal across the frozen domain or explicitly limited);
4. a decision rule for invalid intervals and for A/B combination;
5. a rule for duplicate effect-size evidence;
6. a witness rule (same witness vs independent witnesses);
7. owner + critic + governance authorization and a new preregistration.

Only after those are frozen may a confirmatory run be considered. No δ, MDE,
error rate or acceptance rule was invented in this package.

### Illustrative structure (NOT a recommendation or a chosen margin)

A TOST-style equivalence test would require two one-sided tests against `±δ`.
For coverage `ĉ` with binomial SE `√(ĉ(1−ĉ)/N)` at N=10,000, the SE is
≈0.0030 (90%), ≈0.0022 (95%), ≈0.0010 (99%). Any δ comparable to these values
would be statistically meaningful; choosing δ is a scientific decision that
cannot be made after looking at confirmatory results.

## 4. Consequences by mode

| Consequence | Mode A | Mode B |
|---|---|---|
| May report observed coverage / CI | Yes | Yes |
| May say "in frozen band" | Yes, as diagnostic | Yes, plus equivalence test |
| May claim method validity | No | Only if δ, α, β pre-specified and met |
| May claim AC-11 statistical completion | No | Only after governance sign-off |
| Needs new preregistration | No | Yes |
| Needs new confirmatory computation | No | Yes (currently forbidden) |

## 5. Interaction with F-07 and family logic

Even a perfect bootstrap would, under the idealized F-07 model, have expected
coverage below nominal by ≈0.0009–0.0010, reducing 99% band acceptance from
≈0.950 to ≈0.821. If an owner chooses to keep B and Type-7, any inferential
claim must account for this analytically or empirically — not by expanding the
frozen band after results.

The existential family rule permits a family to "pass" on one witness while
other methods fail; it is not a universal-validity claim. Duplicate β variants
cannot be counted as independent witnesses without an owner ruling.

## 6. Required decision text

See `MINIMUM_OWNER_DECISIONS.md` items 1–4 and `OWNER_DECISIONS_REQUIRED.md`
items 1–4. Until they are answered, every statistical conclusion in this
package remains `BLOCKED / OWNER DECISION REQUIRED`.
