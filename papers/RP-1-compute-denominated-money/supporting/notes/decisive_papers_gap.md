# Decisive papers gap: is "λR > P" (reserve exceeds market depth) already in the stablecoin literature?

Claim under test: a stablecoin's redemptions are met by **selling the issuer's own equity/governance token** from a reserve R, at token price P, with linear price impact λ per unit sold (inverse depth). Redemption self-amplifies (death spiral) **iff λR > P**. Second question: does either paper argue that a currency backed by a **non-storable good** forces the issuer to hold its own equity (reflexivity)?

Method note: full texts of d'Avernas–Maurin–Vandeweyer (Sept 2022 draft) and Li–Mayer (Dec 2021 draft) were downloaded and read with `pdftotext`; searches for "depth", "price impact", "elastic", "spiral", "governance token", "reflex", "non-storable" were run over both. Quotes below are verbatim from those PDFs. Later versions (MS 2026 for d'Avernas et al.; Sept 2025 retitle for Li–Mayer) were **not** accessible in full (403 / non-PDF response). Retrieved 2026-11-27.

## Q1. d'Avernas, Maurin & Vandeweyer, "Can Stablecoins be Stable?"

### Takeaway
No depth or price-impact condition on the equity/governance token appears anywhere in the paper. The model deliberately abstracts from how equity tokens are sold ("only the total value of equity … matters"). The peg breaks when **the buyback cost exceeds the present value of future seigniorage** (a limited-liability / solvency condition). It is not a market-microstructure condition. Their λ is a **Poisson jump intensity of demand shocks**, not price impact. A reader skimming for "λ" could wrongly map it onto the claim.

### Cited Findings
- Citation: Adrien d'Avernas, Vincent Maurin, Quentin Vandeweyer, "Can Stablecoins be Stable?", working paper dated September 1, 2022 (FDIC 21st Annual Bank Research Conference copy) — [FDIC PDF](https://www.fdic.gov/analysis/cfr/bank-research-conference/annual-21st/papers/davernas-paper.pdf); mirror [UW Foster PDF](https://foster.uw.edu/wp-content/uploads/2022/07/6a-Stablecoins.pdf). Published as *Management Science*, DOI 10.1287/mnsc.2024.06992. Search indexing gives the date 2026-05-26. The journal page returned HTTP 403, so the published text was **not read** — [INFORMS](https://pubsonline.informs.org/doi/abs/10.1287/mnsc.2024.06992); [BFI listing](https://bfi.uchicago.edu/working-paper/can-stablecoins-be-stable).
- Abstract (2022): "Even under full commitment, the stablecoin peg is vulnerable to large demand shocks. Backing stablecoins with collateral helps to stabilize the platform but is costly for the platform's equity (token) holders. Combined with collateral, decentralization can act as a substitute for commitment." — [FDIC PDF](https://www.fdic.gov/analysis/cfr/bank-research-conference/annual-21st/papers/davernas-paper.pdf)
- **The equity-token sale mechanism is explicitly abstracted away**: "As in most traditional corporate finance settings, it is only the total value of equity (or market capitalization) that matters for equilibrium, and thus we do not need to separately keep track of the nominal quantity of equity tokens outstanding and their price per unit. Consequently, we also abstract from the exact mechanism that the platform uses to buy back stablecoins by diluting governance token holders." (§2.4) — [FDIC PDF](https://www.fdic.gov/analysis/cfr/bank-research-conference/annual-21st/papers/davernas-paper.pdf)
- Footnote 4 assumes equity can be issued without friction: "This ability of stablecoin platforms to issue equity shares or 'tokens' continuously at no substantial cost is crucial to allow pure algorithmic stablecoins to perform the equivalent of open market operations without holding any tangible asset on their balance sheets." — same source
- The only "price impact" in the paper concerns the **stablecoin**, not the equity token: "As a monopolistic issuer, the platform has price impact. For instance, if it issues a large amount of stablecoins, the price may drop…" (§2.3) — same source
- Proposition 1: "There always exists a zero-price equilibrium in which p_t = 0, for all t ≥ 0." — same source
- Proposition 2 (full commitment, unlimited liability): there is a target demand ratio a*_ul = argmax ℓ(A,C)C, an interest rate δ*_ul = r − ℓ(a*_ul), and collateral φ*_ul = 0. "With unlimited liability, the platform is always able to perform these adjustments and, as a result, always maintains the peg." — same source
- **The binding constraint is solvency** (eq. 12): E_t = E[∫_t^τ e^{−r(s−t)}(ℓ(A_s,C_s)C_s + (µ^k − r)φC_s) ds] − (p_t − φ)C_{t−} ≥ 0. In the authors' words: "the equity value of the platform at time t is thus equal to the value of a new platform that starts with zero stablecoins, net of the cost of repurchasing all outstanding stablecoins." — same source
- Proposition 3 (purely algorithmic, φ = 0): "The region [0, a̲] in which the peg is lost is non-empty", with p(a) = (a/a̲)^{−γ}. The authors' gloss: "For a large enough drop, however, this repurchase cost exceeds the net present value of liquidity benefits. In that case, repurchases cannot be financed through equity dilution and the peg is lost. This result is analogous to Del Negro and Sims (2015) and Reis (2015)…" — same source
- **Notation trap**: in eq. (21), r + λ = −µγ + (σ²/2)(1+γ)γ + λξ/(ξ−γ), and in Fig. 2 "ξ = 6, λ = 0.10". Here λ is the arrival intensity of downward demand jumps (with jump-size parameter ξ). It is not price impact. — same source
- Proposition 4 (fully collateralized): "The peg is always maintained; that is, a̲ = 0." — same source
- Proposition 5 (existence): max_a ℓ(a) ≥ r − µ + λ/(ξ+1) if φ = 0, and ≥ r − µ^k if φ = 1. Corollary 1: "An uncollateralized platform value can exist only if stablecoin demand grows; that is, if µ − λ/(ξ+1) ≥ 0." The authors connect this to "Ponzi scheme" claims. — same source
- Empirically, they say Terra and NuBits match the model: "the market capitalization of their governance tokens fell to zero at the time of losing the peg." — same source
- The search found no discussion of non-storable backing goods or of an issuer being forced to hold its own equity. (Grep for "storable", "reflex": no hits.) — same source

### Inferences
- d'Avernas et al. is the closest formal model of "buybacks financed by equity dilution." Its failure condition is *fundamental*: repurchase cost > PV of future seigniorage. The claim under test is *microstructural*: impact-adjusted sale proceeds fall short. These are complementary. The paper's frictionless-issuance assumption (fn. 4, §2.4) is exactly the gap that a λR > P condition fills, and RP-1 can cite fn. 4 as the explicit assumption being relaxed.
- Under linear impact, selling q units raises Pq − λq²/2. That peaks at q = P/λ, where marginal proceeds P − λq reach zero. So λR > P means the reserve is larger than the proceeds-maximizing sale size: selling past that point *lowers* total dollars raised. This is my reading of the claim, not something stated in the paper.

### Gaps
- The 2026 *Management Science* version was not accessible (403). Referees may have added an equity-market friction. This should be checked through library access before claiming novelty against the final version.

## Q2. Li & Mayer, "Money Creation in Decentralized Finance: A Dynamic Model of Stablecoin and Crypto Shadow Banking"

### Takeaway
Li–Mayer has no depth or price-impact condition either. A "run" is imposed exogenously at the point where excess reserves C = M − SP reach zero. Reserves are an exogenous risky dollar asset (volatility σ), not the issuer's own token. Governance-token issuance appears only as an extension with **exogenous fixed and proportional issuance costs (χ0, χ1)**, which are not endogenous price impact. The headline result is optimal *debasement* (an "instability trap"), not a reflexive spiral.

### Cited Findings
- Citation: Ye Li and Simon Mayer, "Money Creation in Decentralized Finance: A Dynamic Model of Stablecoin and Crypto Shadow Banking", draft dated December 22, 2021 — [NTU-hosted PDF](https://econ.ntu.edu.tw/wp-content/uploads/2023/12/HKBU_1110310.pdf); also CESifo WP 9260 — [RePEc](https://econpapers.repec.org/RePEc:ces:ceswps:_9260); [Stanford SDR](https://purl.stanford.edu/kb917bq1515). The paper was later retitled "Financial Intermediation with Fragile Seigniorage: A Dynamic Model of Stablecoin Issuers" (Sept 16, 2025), and that version says it "was previously circulated under the title 'Money Creation in Decentralized Finance…'". The 2025 PDF link returned HTML instead of a PDF and was **not read** — [PKU link](https://nsd.pku.edu.cn/pub/chnsd/docs/20251009145711981111.pdf); summary at [CMU Tepper](https://tepperspectives.cmu.edu/all-articles/financial-intermediation-with-stablecoins/).
- Abstract (2021): "The model rationalizes a variety of stablecoin management strategies commonly observed in practice and characterizes an instability trap: Stability lasts for long time, but once debasement happens, price volatility persists. Capital requirement improves price stability but fails to eliminate debasement. Restricting the riskiness of reserve assets can surprisingly destabilize price." — [NTU PDF](https://econ.ntu.edu.tw/wp-content/uploads/2023/12/HKBU_1110310.pdf)
- **The run is an assumed threshold, not derived**: "we assume that the platform is liquidated and token price and platform owners' value falls permanently to zero when the platform's equity (i.e., the excess reserves, M_t − S_tP_t) becomes negative… a run occurs the first time the stablecoin becomes under-collateralized and excess reserves M_t − S_tP_t fall below a critical threshold C̲ which we set to zero." Also: "While we do not explicitly model users' decisions to run…" (§3) — same source
- Proposition 3 (Risk Aversion, Token Volatility, and Token Usage): effective risk aversion γ(C) strictly decreases in C. There is a C̃ such that on (0, C̃), σ^P(C) = σ − η/(γ(C)N) ∈ (0, σ), and on [C̃, C̄], σ^P(C) = 0. — same source
- Proposition 4 (Endogenous Token Price Regimes): "At C ∈ [C̃, C̄] … the platform maintains token price equal to one, i.e., P(C) = 1. At C ∈ (0, C̃), token price comoves with the platform's excess reserves (i.e., P′(C) > 0)." Gloss: "By allowing token price to comove with its excess reserves, the platform off-loads the risk in its dollar reserves to users and thereby prevents liquidation." — same source
- Governance tokens are modeled as costly but frictionless-in-price equity issuance (§4.3): "We now allow the platform to raise dollar funds by issuing equity shares subject to a fixed financing cost, χ0, and a proportional cost, χ1, following Bolton et al. (2011)…" The result is that the platform issues only at C = 0. — same source
- Reserves are a separate risky asset, not the issuer's own token: "Governance tokens can be issued to replenish reserves, just as traditional corporations can raise cash by issuing equity. A stablecoin issuer essentially takes a leveraged bet on the value of reserve assets." — same source
- The paper treats run thresholds below zero as out of scope: "a global games approach … may possibly support a negative run threshold. The study of equilibria with randomization or a global games based run mechanism are beyond the scope of the paper." (fn. 50) — same source
- The search found no discussion of non-storable backing goods or forced own-equity holding. — same source

### Inferences
- The proportional cost χ1 is the nearest thing to a depth term, but it is constant per dollar raised. A constant cost cannot create a threshold of the form λR > P, because that threshold comes from impact that *grows with sale size*. Li–Mayer therefore does not anticipate the claim.

### Gaps
- The 2025 retitled version was not read in full. The CMU summary mentions only a "risk paradox" and capital requirements, which gives no sign that a depth condition was added. That evidence is indirect.

## Q3. Forward citations of Klages-Mundt & Minca (2019/2021) and Liu, Makarov & Schoar (2023)

### Takeaway
Google Scholar refused automated access (HTTP 301/consent). Semantic Scholar rate-limited the requests (429). I used **OpenAlex** "cites:" lists instead: Liu–Makarov–Schoar W4366818040 has 112 citing works, and Klages-Mundt & Minca W2948682647 has 63; 155 unique works were retrieved. Titles and abstracts were keyword-screened. **No citing paper states λR > P or an equivalent closed-form reserve-vs-depth condition.** The closest is a 2026 paper in an obscure venue, which defines a peg-defense threshold as depth ÷ closed-loop gain.

### Cited Findings
- OpenAlex records: "Anatomy of a Run: The Terra Luna Crash" (NBER w31160), cited_by_count 112 — [OpenAlex](https://api.openalex.org/works/doi:10.3386/w31160). "(In)Stability for the Blockchain: Deleveraging Spirals and Stablecoin Attacks" (Cryptoeconomic Systems, 2021), cited_by_count 63 — [OpenAlex](https://api.openalex.org/works/doi:10.21428/58320208.e46b7b81). Only this DOI version of Klages-Mundt & Minca was checked. Its arXiv 1906.02152 record may hold more citations.
- Closest hit: Charles D. Schaper, "Deterministic Navigation of Algorithmic Stablecoin Devaluations: An H-infinity Robust Control Framework over the Tc Liquidity Manifold", *Annals of the Chrysene Formalism* 1(1), Sept 10, 2026, DOI 10.68366/nf1qx191 — [article page](https://chrysene.com/index.php/acf/article/view/27); [PDF](https://chrysene.com/index.php/acf/article/download/27/54/169). It defines market depth as "the Invariant Algorithmic Ceiling, τ_max", described as "the finite capacity of the broader market to absorb u(t) without suffering a catastrophic price impact on the secondary asset." It defines the "Kinematic Tether Limit" as r_tol = τ_max / ‖T_uw‖_∞, a cap on disturbance size, worked out numerically as 100/8 = 12.5. It models sister-token decay as P_arb(S) = P_arb,0·e^{−λ(S − S_0)}, with the actual mint rate given by u_act = min(u_req, τ_max). Its threshold is stated in terms of disturbance size and a control gain, **not** reserve size versus price/impact, and it is not λR > P. The venue is single-author, with nonstandard terminology ("topological scission", "Isomorphic Divergence") and unknown peer-review quality.
- "ESSAYS ON STABLECOINS' STABILITY" (LSU dissertation, 2025) gives empirical evidence that during the UST run "market depth across various centralized cryptocurrency exchanges deteriorated within hours after the arbitrage mechanism failed". The evidence is empirical, with no threshold condition. — [DOI](https://doi.org/10.31390/gradschool_dissertations.6886)
- "Risks of Stablecoins in the DeFi Ecosystem" (2026) concludes in its abstract that "Algorithmic models amplify reflexive feedback loops". This is a qualitative event study. — [DOI](https://doi.org/10.2991/978-94-6239-604-3_13)
- **Side finding for the wider novelty review** (compute money): "ClawCoin: An Agentic AI-Native Cryptocurrency for Decentralized Agent Economies" (arXiv 2604.19026, 2026) presents "a tokenized, compute-cost-indexed unit of account and settlement asset for decentralized agent economies", built from "a robust basket index over standardized prices; an oracle…; a NAV-based mint/redeem vault with coverage thresholds and rate limits". The abstract does not mention a non-storability or own-equity argument. — [DOI](https://doi.org/10.48550/arxiv.2604.19026)

### Inferences
- With exponential impact P(S) = P0·e^{−λΔS}, the most that can ever be raised is P0/λ. The analogue of the claim would then be "obligation > P0/λ ⇒ unfundable". Schaper's paper does not derive this. It is my observation, and it shows that the depth-cap idea is close by in the 2026 literature even though the claim's exact form is not there.

### Gaps
- Google Scholar "cited by" could not be queried. OpenAlex coverage of SSRN-only working papers is incomplete, so SSRN-only citing papers may be missing.
- The screen used titles and abstracts only. A citing paper could state such a condition in its body text without mentioning depth or impact in the abstract.

## Q4. Hillion & Vermaelen (2004), "Death spiral convertibles"

### Takeaway
The paper is empirical, and its valuation formula explicitly **ignores market impact**. It has no depth or price-impact threshold. Its relevance is conceptual: the "death spiral" comes from conversion at a discount to a floating price, which invites short selling (the "faulty contract design hypothesis").

### Cited Findings
- Citation: Pierre Hillion and Theo Vermaelen, "Death spiral convertibles", *Journal of Financial Economics* 71(2), 381–415, Feb 2004 — [IDEAS/RePEc](https://ideas.repec.org/a/eee/jfinec/v71y2004i2p381-415.html). I read the May 2001 working paper, not the JFE version — [OU-hosted PDF](https://www.ou.edu/dam/price/Finance/CFS/paper/pdf/Vermaelen.pdf).
- Abstract (2001): "On the basis of all 487 issues announced before August 1998 … an investor who buys the common stock of the issuer loses, on average, 34 % of his wealth one year after the issue date… The most important predictor of poor long-term performance is the discount." — same source
- Valuation (§2.5): "the value of a death spiral convertible (ignoring market impact) is equal to V_t = F_t/(1 – d) + L_t(σ, n, τ) + C_t(S_t, σ, S_h) − P_t(S_t, σ, S_l)" — same source
- The mechanism is stated as a hypothesis: the "faulty contract design hypothesis" says a floating-priced convertible "invites short selling by the buyers and/or their followers". The rival "signaling hypothesis" is that the issuer was already in trouble. The authors "find support for both hypotheses". — same source

### Inferences
- Hillion–Vermaelen is the corporate-finance precedent for issuance at a floating price causing dilution and further price falls. It gives no condition on size versus depth. It counts as prior art for the *phenomenon*, not for the *threshold*.

### Gaps
- The published JFE version was not read. The 2001 draft could differ, but a theory threshold appearing in the final version is unlikely given the paper's empirical design.

## Q5 (cross-cutting). Does any of these papers argue that a non-storable-good–backed currency forces the issuer to hold its own equity?

### Takeaway
No. In all four primary texts, a search for "storable" and "reflex" found nothing on this argument. d'Avernas et al. compare purely algorithmic backing (own equity) with exogenous collateral. Li–Mayer use an exogenous risky reserve. Neither connects the choice of backing to whether the underlying good can be stored.

### Cited Findings
- d'Avernas et al. treat collateral as an exogenous asset with holding cost r − µ^k. In their words: "the collateral holding cost can be interpreted as a liquidity benefit from holding the underlying asset, which the platform forgoes when using the asset as collateral." — [FDIC PDF](https://www.fdic.gov/analysis/cfr/bank-research-conference/annual-21st/papers/davernas-paper.pdf)
- Li–Mayer's reserves are "invested in risky assets", with losses "absorbed by the equity position". — [NTU PDF](https://econ.ntu.edu.tw/wp-content/uploads/2023/12/HKBU_1110310.pdf)

### Inferences
- Within these papers, (a) the λR > P depth threshold for equity-sale-funded redemption and (b) the non-storability → own-equity reserve argument both appear **unanticipated**. d'Avernas et al. fn. 4 / §2.4 is the explicit frictionless assumption to cite as the point of departure.

### Gaps
- Novelty is only established against these specific papers and an abstract-level screen of 155 citing works. The MS 2026 and Li–Mayer 2025 versions remain unread.
