# RP-1: Compute-Denominated Money with In-Kind Redemption

*Non-storable backing, reflexive reserves, and a capacity clearinghouse*

| Field | Value |
|---|---|
| ID | RP-1 |
| Title | Compute-Denominated Money with In-Kind Redemption: Non-storable backing, reflexive reserves, and a capacity clearinghouse |
| Authors | Apeiron Labs (Apeiron project, Arcform LLC). Originally issued as Apeiron Labs Working Paper RP-1 |
| Version | 1.0 (paper dated 27 November 2026; imported into this repository 2026-12-21) |
| Date | 2026-12-21 |
| Status | Draft working paper. Not peer reviewed. The pre-submission checks listed below are open. |
| Licence | Text, figures and bibliography: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| Paper | [`rp1-compute-money.pdf`](rp1-compute-money.pdf) (15 pages) |

## Abstract

Computation cannot be stored, so an issuer of durable compute-denominated
claims cannot hold the backing good in reserve. The paper makes three
contributions:

1. **A reserve classification.** Under three stated assumptions, such an issuer
   can hold only its own equity token or claims on future production.
2. **A depth condition, λR > P.** When the issuer's own-equity reserve exceeds
   market depth, redemption destroys more net equity than it retires, and less
   than half of the marked reserve is realisable. This sharpens the
   market-capitalisation heuristic of the stablecoin literature.
3. **A capacity clearinghouse.** Units are issued only against measured,
   bonded capacity (S ≤ m·ΣQ) and redeemed in compute, so the issuer never
   sells equity to meet a redemption.

The residual risk is correlated non-delivery by suppliers. A payoff model shows
that coverage is bound by collectible collateral: at the prototype's parameters
the defence covers a spot-price spike of 1.20× the index under a 90% equity
drawdown, or 1.25× with its conditional funding legs live. These are model
outputs, not market data.

## Files

| File | Contents |
|---|---|
| [`rp1-compute-money.pdf`](rp1-compute-money.pdf) | The paper, as built from the LaTeX source on 27 November 2026 |
| [`rp1-compute-money.tex`](rp1-compute-money.tex) | LaTeX source |
| [`references.bib`](references.bib) | Bibliography (46 entries) |
| [`supporting/literature-review.md`](supporting/literature-review.md) | The novelty review that the paper's related-work section rests on: a verdict per claim, with every source |
| [`supporting/notes/`](supporting/notes/) | Raw literature notes from the review, by topic. They are working notes: items marked *secondary*, *abstract only* or *unverified* were not read in full and should not be cited from here |

## Building the PDF

The PDF in this folder is the version built from the source as committed. To
rebuild it you need a TeX distribution with `latexmk`, `pdflatex` and `bibtex`,
and the packages `mathpazo`, `pgfplots`, `natbib`, `titlesec`, `fancyhdr`,
`enumitem`, `microtype`, `booktabs`, `tabularx`, `caption` and `hyperref`.

```sh
cd papers/RP-1-compute-denominated-money
latexmk -pdf rp1-compute-money.tex
```

`latexmk` runs `pdflatex` and `bibtex` as many times as the references need,
and `latexmk -c` removes the intermediate files afterwards. Without `latexmk`,
the equivalent is:

```sh
pdflatex rp1-compute-money.tex
bibtex rp1-compute-money
pdflatex rp1-compute-money.tex
pdflatex rp1-compute-money.tex
```

## How the paper relates to the Apeiron code

The mechanism the paper describes is implemented as a prototype in the Apeiron
runtime. The Apeiron repository is not public at the time of writing, so the
paper is written to be read without it. The table below records where each
number comes from, for readers who do have access.

Every parameter and coverage figure was checked against the code when the paper
was written (2026-11-27, by running the tests below). On 2026-12-21 the
parameter constants and the named tests were checked again by reading the
source at commit `e6b37f6` of the Apeiron repository: every constant still has
the value in Table 1 of the paper, and every named test still exists. The tests
were not re-run on that date.

| Paper | Source in the Apeiron code (commit `e6b37f6`) |
|---|---|
| Table 1, parameters | `crates/apeiron-runtime/src/capacity.rs`: `ISSUANCE_MARGIN_BPS` 5,000; `PERFORMANCE_BOND_BPS` 2,000; `CU_SERVICE_CAP_BPS_PER_WINDOW` 1,250; `UNDERWRITING_PREMIUM_BPS` 100; `CU_RETAINER_BPS_PER_WINDOW` 50; `CU_REDEMPTION_BASE_FEE_BPS` 25; `CU_CONGESTION_FEE_MAX_BPS` 500; `IDLE_DECAY_RETAIN_BPS` 7,500; `MISS_DECAY_RETAIN_BPS` 2,500; `MAX_CONSECUTIVE_MISSES` 3. `crates/apeiron-core/src/types/ecl.rs`: `ECL_RATE_BAND_BPS` 500; `ECL_SCARCITY_BAND_MAX_BPS` 1,000 |
| Table 2, coverage | `crates/apeiron-runtime/src/worker_incentive_sim.rs`: tests `report_shipped_coverage`, `report_funded_coverage`, `report_post_slash_coverage` (1.20, 1.25, 1.05 and 1.06 reproduced on 2026-11-27; 23 of 23 tests passed) |
| §5.3, band bounds | the same file: `seam_a_report_derived_bounds`, `seam_a_shipped_band_cap_is_inside_the_derived_bound` (passed on 2026-11-27) |
| Appendix C arithmetic | Equation (5) by hand: 0.204 and 0.259 |

With access to the repository, the figures reproduce with:

```sh
cargo test -p apeiron-runtime --lib worker_incentive_sim -- --nocapture
```

If any of these constants or tests change, the paper must be updated with them.

## Evidence and limits

- The coverage figures are outputs of a one-window payoff model for a
  representative worker, not measurements of a market. The unit does not
  trade, and the prototype has not run on a public network.
- Section 8 of the paper lists the model's limits in full: thin re-delivery
  auctions, the quantity gate, heterogeneous compute, model scope, the absence
  of market evidence, legal classification, and the host system's lack of an
  independent audit.
- Two analytical results, the service-cap frontier (Corollary 2(b)) and
  duration matching (Corollary 2(c)), are not yet validated by simulation.

## Before external submission

From the paper's Appendix B, still open:

- Read the primary texts now cited from secondary accounts: Graham (1937, 1944),
  Hayek (1943), Friedman (1951).
- Read ClawCoin (arXiv:2604.19026) in full: what its vault holds and what it
  pays on redemption.
- Confirm Openmesh's capacity tokens beyond the landing page: launch status and
  peg.
- Check the published versions of d'Avernas et al. and Li & Mayer for an added
  equity-market friction.
- Complete the two author lists marked "not verified" in `references.bib`.
- Survey earlier "computation as money" proposals (proof-of-useful-work
  currencies).
- Simulate the two analytical results not yet validated (Corollary 2(b) and
  2(c)).
- Obtain an independent adversarial review.

If ClawCoin or Openmesh turns out to redeem a fungible compute unit in kind
across providers, the contribution narrows to §§2–3 and the enforcement
analysis.

## Disclosure

The paper describes a system designed and prototyped by Apeiron Labs, which has
a commercial interest in it. The literature review and the drafting were carried
out with the assistance of an AI system; Apeiron Labs is responsible for all
claims.

## How to cite

> Apeiron Labs. *Compute-Denominated Money with In-Kind Redemption:
> Non-storable backing, reflexive reserves, and a capacity clearinghouse.*
> Apeiron Labs Working Paper RP-1, version 1.0, November 2026. Draft, not peer
> reviewed.

The glossary at [`../../docs/glossary.md`](../../docs/glossary.md) defines the
terms the paper shares with the rest of this repository (CU, measured capacity,
issuance margin, in-kind redemption and others).
