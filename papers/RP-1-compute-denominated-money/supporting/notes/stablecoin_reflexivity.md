# Stablecoin reflexivity, death spirals and formal instability conditions (novelty check for "λR > P")

Claim under test: a stablecoin whose redemptions are met by SELLING the issuer's own equity/governance token from a reserve R self-amplifies (death spiral) iff λR > P, where P is the equity-token price and λ is price impact per unit sold (inverse depth), i.e. "the reserve is larger than market depth". A second claim: backing by a non-storable good forces the issuer to hold its own equity (reflexivity).

Method note: full text was read, via local pdftotext, for Klages-Mundt & Minca 2019/2021, Klages-Mundt & Minca 2020/2022, Klages-Mundt et al. 2020, Liu–Makarov–Schoar (NBER conference draft), Uhlig (NBER w30256, front matter and propositions only), Brunnermeier & Pedersen (RFS 2009), Greenwood–Landier–Thesmar (2011 draft) and Ma–Zeng–Zhang (2023 Stern draft). Gorton & Zhang, d'Avernas–Maurin–Vandeweyer, Li & Mayer, BIS bulletins, and the Iron Finance analyses were NOT read in full. See Gaps.

## Q1. Klages-Mundt & Minca: what conditions do they derive, and do they use a market-depth or price-impact term?

### Takeaway
Neither paper states a reserve-vs-depth condition. Both model the stablecoin's own price with an exogenous constant-elasticity demand. They keep collateral prices EXOGENOUS. They explicitly leave endogenous, "equity-like" collateral (Terra UST, Synthetix sUSD) and the price impact of liquidations as future work. On MKR as "last-resort" recapitaliser they raise the market-depth problem only qualitatively.

### Cited Findings
- Citation: A. Klages-Mundt, A. Minca, "(In)Stability for the Blockchain: Deleveraging Spirals and Stablecoin Attacks," arXiv:1906.02152v3 (2 Mar 2021; initial release June 2019); later in *Cryptoeconomic Systems*. The abstract says these markets "face deleveraging feedback effects that cause illiquidity during crises and exacerbate collateral drawdown." — [arXiv](https://arxiv.org/abs/1906.02152)
- The main formal limit is Prop. 4. A speculator with asset value z "cannot decrease DStablecoin supply at t more than Δ⁻ := z/(z+x)·y", and "even with additional capital … not … by more than y", where −y is the "free supply" of stablecoin. This bounds deleveraging by stablecoin liquidity. It is not a condition on the equity token. — [arXiv 1906.02152](https://arxiv.org/abs/1906.02152)
- They define a deleveraging spiral as "a feedback loop in leverage reduction and drying liquidity … the speculator repurchases DStablecoin to reduce leverage at increasing prices." Their worked example (Table 1) uses "constant unit demand elasticity." — [arXiv 1906.02152](https://arxiv.org/abs/1906.02152)
- They describe the governance-token sale mechanism but give no condition for it. Quote: "In Dai, MKR serves a certain 'last resort' role … If there is a collateral shortfall, then new MKR is minted and sold to cover Dai liabilities … This may not always be possible as the MKR market can similarly face illiquidity and the market cap may not be high enough to cover shortfalls." They also note that MKR holders may prefer an early shutdown "before MKR would be inflated." — [arXiv 1906.02152](https://arxiv.org/abs/1906.02152)
- Endogenous collateral is listed as future work: "Incorporate endogenous feedback of liquidations on Ether price … This is similarly important for endogenous collateral stablecoins like Synthetix sUSD and Terra UST, in which a system equity-like asset is used as collateral." They also list "estimate the price impact of liquidations" as a proposed risk *indicator*. — [arXiv 1906.02152](https://arxiv.org/abs/1906.02152)
- Citation: A. Klages-Mundt, A. Minca, "While Stability Lasts: A Stochastic Model of Non-Custodial Stablecoins," arXiv:2004.01304v3 (2022); *Mathematical Finance* 32(4):943–981 (2022). — [arXiv](https://arxiv.org/abs/2004.01304); [RePEc](https://econpapers.repec.org/RePEc:bla:mathfi:v:32:y:2022:i:4:p:943-981)
- The conditions in "While Stability Lasts" are stopping-time barriers on expected leverage, not a parameter inequality. Quote: "τ is the hitting time of E[1/L_{t+1}|F_t] > 1/L_t; … S1 is the hitting time of E[L_{t+1}|F_t] < L_t." Theorems 1–2 bound large deviations and quadratic variation in the stable domain. Theorem 3: "Restarting the process at S1, (L_{t∧S2}) is a supermartingale and (Z_{t∧S2}) is a submartingale", which is the deflationary spiral. Theorems 4–5 show higher variance in the unstable domain. — [arXiv 2004.01304](https://arxiv.org/abs/2004.01304)
- Scope exclusion, quoted: their model covers stablecoins "backed by overcollateralization in assets that have value exogenous to the stablecoin system as opposed to assets whose value is circularly derived from the stablecoin itself." They add that partially backed coins like Terra UST "are subject to death spiral risks from runs and speculative attacks due to insolvency," for which "classical models for money market funds and currency pegs apply." — [arXiv 2004.01304](https://arxiv.org/abs/2004.01304)
- Remark 2 notes fire-sale cascades "when the collateral asset price is endogenous … and can be depressed from the market impact of liquidations." Section 6 says: "One possible way to endogenize collateral prices is via an inverse demand function … left for future research." — [arXiv 2004.01304](https://arxiv.org/abs/2004.01304)
- Citation: A. Klages-Mundt, D. Harz, L. Gudgeon, J.-Y. Liu, A. Minca, "Stablecoins 2.0: Economic Foundations and Risk-based Models," AFT 2020, arXiv:2006.12388. It defines endogenous collateral as "an asset created with the purpose of being collateral for the stablecoin … few, if any, competing uses outside of the stablecoin system. Examples include SNX … and 'shares' in seigniorage shares." Its "value is derived from a self-fulfilling coordination of 'confidence'." It also states: "For endogenous collateral, liquidations can cause a liquidity and fire sale effect on the collateral asset market in addition to a feedback effect on reduced expectations." It proposes defining "the COL price return as a function of the decision variables" but gives no closed-form condition. — [arXiv 2006.12388](https://arxiv.org/abs/2006.12388)

### Inferences
- The Klages-Mundt/Minca line is the most direct prior work. They name the exact mechanism (minting and selling the equity token to cover shortfalls, which "may not always be possible as the MKR market can … face illiquidity") and point to the missing tool (an inverse demand function for endogenous collateral). They do not derive a λR-vs-P threshold. A λR > P paper would fill a gap these authors flagged themselves, so it should cite them as the problem statement.
- Their "spiral" mostly runs the other way: the stablecoin's price goes UP in a short squeeze while collateral is exogenous. The claim under test is a downward spiral in the equity token, which is a different object.

### Gaps
- I did not check the published *Cryptoeconomic Systems* version of (In)Stability for added endogenous-collateral results, or later Klages-Mundt work (e.g., a PhD thesis) that might formalise the extension.

## Q2. Formal analyses of the Terra/UST–LUNA collapse: does any give a mint/burn spiral condition?

### Takeaway
Liu–Makarov–Schoar give the closest qualitative condition. The peg works only if "negative feedback from converting UST to LUNA on the price of LUNA is limited", and the system is fragile when "the market cap of UST is close to that of LUNA". That is a **supply vs market-cap** ratio, not reserve vs depth. Uhlig's formal model is a gradual run driven by probabilities of suspended convertibility, with no price-impact parameter in the stability condition. No paper read states λR > P.

### Cited Findings
- Citation: J. Liu, I. Makarov, A. Schoar, "Anatomy of a Run: The Terra Luna Crash," NBER Working Paper 31160 (2023); SSRN 4416677. — [NBER](https://www.nber.org/papers/w31160); [conference PDF](https://conference.nber.org/conf_papers/f188066/f188066.pdf)
- §2.2, quoted: "For the peg mechanism to work it has to be that (1) the price of LUNA supplied by oracles is accurate, (2) arbitrageurs have incentives to defend the peg, and (3) any negative feedback from converting UST to LUNA on the price of LUNA is limited … if a swap of UST for LUNA … is expected to lead to a significant decline in the LUNA price then any LUNA holder would be better off selling LUNA ahead of the swap resulting in a run on LUNA." — [conference PDF](https://conference.nber.org/conf_papers/f188066/f188066.pdf)
- On when condition (3) holds: "if the supply of UST is negligible relative to the market cap of LUNA … expected dilution should be minimal." They draw an analogy to warrant dilution. Fully rational pricing implies "swapping even large quantities UST for LUNA could have no effect on the LUNA price". If investors ignore dilution, however, "the states of the world where the market cap of UST is close to that of LUNA are expected to be fragile and prone to a run on LUNA." — [conference PDF](https://conference.nber.org/conf_papers/f188066/f188066.pdf)
- They treat the point where LUNA's and UST's market caps crossed as a "salient synchronization event". It "may not hold any particular significance for fully rational investors," but many investors read it as a sell signal. They cite Hillion & Vermaelen (2004), "Death spiral convertibles," *JFE*, as an analogue. — [conference PDF](https://conference.nber.org/conf_papers/f188066/f188066.pdf)
- They mention "price impact when selling" as a friction and document a Terra on-chain swap cap with a fee/spread: $400k/day at 2%, later raised to $293M/day. Price impact is measured empirically and does not enter a threshold. — [conference PDF](https://conference.nber.org/conf_papers/f188066/f188066.pdf)
- Facts from the paper: LUNA supply went "from 1 billion to 6 trillion" while the price fell from about $80 to almost zero in three days. — [NBER](https://www.nber.org/papers/w31160)
- Citation: H. Uhlig, "A Luna-tic Stablecoin Crash," NBER WP 30256 (July 2022); CEPR DP17465. Abstract, quoted: "Agents price LUNA, taking into account these probabilities as well as the ongoing inflow from burning UST coins. Agents sell their UST coins when the probability of an eventual suspension of convertibility exceeds some agent-specific threshold." The propositions are ODE solutions for LUNA pricing given a burn rate (Prop. 1, 2). I found no market-depth parameter in the propositions I scanned. — [NBER w30256](https://www.nber.org/papers/w30256)
- LMS's literature review names further equilibrium models I did not read: "d'Avernas et al. (2022) and Li and Mayer (2022) develop equilibrium models of the [stablecoin] … [stable] for small shocks" but not large ones. — [conference PDF](https://conference.nber.org/conf_papers/f188066/f188066.pdf)

### Inferences
- LMS's condition (3) is the qualitative version of the claim, and their operational proxy is UST supply / LUNA market cap. The λR > P claim swaps market *cap* for market *depth* (1/λ). The paper could say this outright: depth, not cap, determines whether selling the reserve self-amplifies, and depth is usually far below cap. That would be a sharpening, provided LMS are credited for the qualitative condition.
- Under linear price impact P(q) = P − λq, selling the whole reserve R drives the price to P − λR, which is ≤ 0 exactly when λR ≥ P. As stated, the condition is close to a definitional consequence of a linear impact model. Its novelty therefore rests on the economic framing and its application (reserve held in own equity because the backing is non-storable), not on the algebra. A referee will likely make this point.

### Gaps
- d'Avernas, Maurin & Vandeweyer, "Can Stablecoins be Stable?", and Li & Mayer (2022), "Money creation in decentralized finance": NOT read. They are the most likely places for a formal large-shock instability condition on algorithmic coins and must be checked before claiming novelty.
- Briola et al. (Terra crash, 2022/23) was not retrieved.
- Lyons & Viswanath-Natraj (2023) cover Tether and Dai, not dual-token designs. Not read.

## Q3. Gorton & Zhang, BIS/Fed/ECB work, and Ma–Zeng–Zhang

### Takeaway
The run literature (Ma–Zeng–Zhang and the classic bank-run frame) models redemptions met by liquidating an *exogenous* reserve asset at a liquidation cost φ. That is a fire-sale discount on outside assets, not dilution of the issuer's own equity. I did not read Gorton & Zhang or the BIS papers.

### Cited Findings
- Citation: Y. Ma, Y. Zeng, A.L. Zhang, "Stablecoin Runs and the Centralization of Arbitrage," NBER WP 33882 (May 2025); 2023 draft. Model, quoted: "the issuer has to liquidate the illiquid reserve asset prematurely at a liquidation cost of φ ∈ (0,1] … the issuer is solvent if and only if λ < 1 − φ," where λ here is the *fraction of investors selling*, not price impact. Prop. 2 gives "a unique threshold equilibrium in which late investors sell … if they obtain a signal below threshold θ*." — [Stern draft PDF](https://pages.stern.nyu.edu/~jh4/SternMicroMtg/Old/SternMicroMtg2023/Papers/stablecoinRuns.pdf); [NBER](https://www.nber.org/papers/w33882)
- MZZ find that secondary-market "price impact of stablecoin sales discourages panic selling and thereby mitigates run risk." Arbitrage concentration acts as a firewall, so in their setting price impact on the *stablecoin* is stabilising. — [Stern draft PDF](https://pages.stern.nyu.edu/~jh4/SternMicroMtg/Old/SternMicroMtg2023/Papers/stablecoinRuns.pdf)
- NBER abstract fact: Tether allows only about 6 agents per average month to redeem directly. — [NBER w33882](https://www.nber.org/papers/w33882)

### Inferences
- MZZ's solvency condition λ < 1 − φ has the same form as the claim (redemption demand against reserve value net of liquidation loss). But φ is a fixed haircut on an exogenous asset, not an endogenous impact on the issuer's own token. The claim's distinctive element is that the reserve and the absorbing asset are the same equity token.
- Note for the paper: MZZ and the claim both use λ, for different things. Use distinct notation to avoid confusion.

### Gaps
- G. Gorton & J. Zhang, "Taming Wildcat Stablecoins" (SSRN 3888752; *U. Chicago Law Review* 2023): the SSRN download returned HTML and I could not access it. From memory it frames stablecoins as private bank notes with no-questions-asked failure, which is not a formal spiral condition. Unverified.
- BIS bulletins and working papers on stablecoin runs and algorithmic stablecoins, plus Fed/ECB notes: not searched within the tool budget.

## Q4. Endogenous and reflexive collateral in the fire-sale literature: is λR > P a known form?

### Takeaway
Linear price impact is standard in fire-sale models: Greenwood–Landier–Thesmar's L matrix, "returns per dollar of net purchase", and Brunnermeier–Pedersen's liquidity-spiral multiplier. These literatures express amplification as a multiplier denominator going to zero or as spillover-weighted exposures. I found no λR > P statement for an issuer selling its *own* equity. The comparison is to the bank-capital "loss spiral" (Brunnermeier–Pedersen), where amplification arises when the initial position runs against the demand pressure.

### Cited Findings
- Citation: M.K. Brunnermeier, L.H. Pedersen, "Market Liquidity and Funding Liquidity," *Review of Financial Studies* 22(6), 2009. Prop. 5(ii) on liquidity spirals: with selling pressure, ∂p₁/∂η₁ = 1 / ( (2/(γ(σ²)²))·m⁺ + (∂m⁺/∂p₁)·x₁ − x₀ ). Quote: "A margin/haircut spiral arises if ∂m⁺/∂p₁ < 0 … A loss spiral arises if speculators' previous position is in the opposite direction as the demand pressure, x₀Z₁ > 0." (Formula transcribed from pdftotext; check typography against the original.) — [Princeton PDF](https://www.princeton.edu/~markus/research/papers/liquidity.pdf)
- Citation: R. Greenwood, A. Landier, D. Thesmar, "Vulnerable Banks," *Journal of Financial Economics* 115(3):471–485, 2015 (2011 draft read). Assumption 3, quoted: "asset sales generate price impact according to F_t = L M′ φ_t, where L is a diagonal matrix of price impact ratios, expressed in units of returns per dollar of net purchase." This is the standard linear-λ fire-sale form. — [NY Fed draft PDF](https://www.newyorkfed.org/medialibrary/media/research/conference/2011/global_sys_risk/vulnerable_banks18.pdf); [RePEc](https://econpapers.repec.org/RePEc:eee:jfinec:v:115:y:2015:i:3:p:471-485)

### Inferences
- The claim's λ maps to GLT's L, made per-unit instead of per-dollar. In the GLT/BP style, a "self-amplifying" result is usually written as a multiplier 1/(1 − κ) with κ = (impact × exposure)/(capital), which blows up at κ → 1. λR > P can be rewritten as κ = λR/P > 1 (impact of the full reserve relative to price). The paper should present it as a special case of this known multiplier logic, applied to own-equity reserves, rather than as a wholly new form. A reviewer familiar with fire-sale literature will see the family resemblance.
- The "death spiral convertibles" corporate-finance literature (Hillion & Vermaelen 2004, cited by LMS) studies floating-price conversion into the issuer's own stock, which is mechanically the closest non-crypto analogue to redeeming by selling own equity. Not read. Check it for a threshold condition.

### Gaps
- Cifuentes, Ferrucci & Shin (2005) and Shleifer & Vishny (1992, 2011) were not read. They may contain an inverse-demand instability condition close in form.
- Hillion & Vermaelen (2004) were not read.

## Q5. Seigniorage-share and dual-token designs (Basis, Frax, Iron/TITAN), and the non-storable-backing argument

### Takeaway
Primary formal analyses of Iron/TITAN, Basis or Frax were not found within the budget. The seigniorage-share concept (Sams 2015) is where the "equity absorbs contractions" design comes from, and Klages-Mundt et al. 2020 classify it as endogenous collateral. I found NO source arguing that backing by a non-storable good forces the issuer to hold its own equity.

### Cited Findings
- Klages-Mundt et al. (2020) cite R. Sams (2015), "A Note on Cryptocurrency Stabilisation: Seigniorage Shares." Quote: in seigniorage shares "an 'equity'-like position insures the system against price risk, absorbing losses when stablecoin demand is low and the supply needs to be contracted," and "there is a ceiling on how much can be absorbed. For seigniorage shares, this is in demurrage of equity holders." — [arXiv 2006.12388](https://arxiv.org/abs/2006.12388)
- KMM 2019/2021 note that in Steem Dollars "Steem Dollars can be redeemed for $1 worth of newly minted Steem, and so redemptions affect all Steem hodlers via inflation." This is an early documented own-equity redemption design. — [arXiv 1906.02152](https://arxiv.org/abs/1906.02152)
- Iron Finance/TITAN: only a secondary summary was found (TITAN "death spiral" in June 2021 after large holders sold). Not a primary or academic source. — [Wikipedia](https://en.wikipedia.org/wiki/Iron_Finance)
- Non-storable backing: searches found an electricity-pegged stablecoin design from LLNL researchers reported in *Cryptoeconomic Systems*, covered by press, and promotional compute-unit tokens (Themelio MEL). None of them discusses reflexivity or own-equity reserves. — [The Block](https://www.theblock.co/post/150701/doe-backed-researchers-propose-solution-to-stablecoin-paradox-an-electricity-peg); [Themelio](https://medium.com/themelio/mel-is-the-only-trustless-stablecoin-a4c512f6065b)
- Related: KMM 2022 argue that non-custodial stablecoins "can only be fully stabilized from deleveraging effects by adding uncorrelated assets, which are currently centralized/custodial." This is a structural impossibility-style argument close in spirit to "non-storable backing forces own-equity reserves". — [arXiv 2004.01304](https://arxiv.org/abs/2004.01304)

### Inferences
- The non-storable argument appears novel as far as this search reached. The closest prior statement is KMM's "stabilisation needs uncorrelated (custodial) assets". The paper's chain of reasoning: a non-storable backing good cannot be held as a reserve, so the only protocol-held reserve is the issuer's own token, which makes it endogenous collateral and therefore subject to the λR > P limit. That should be framed as extending KMM's point and Klages-Mundt et al.'s endogenous-collateral taxonomy.
- Overall novelty assessment: (a) the qualitative mechanism is well known (KMM 2019 on MKR; LMS condition (3); Sams' seigniorage shares). (b) The specific depth-based threshold λR > P was not found stated in any source read. LMS use market cap, KMM say "illiquidity … and market cap" without a formula, and MZZ use an exogenous haircut. (c) The algebra is the linear-impact special case of known fire-sale multipliers, so present it as a sharpening, not a new instability theory.

### Gaps
- Not checked: Frax/Basis formal analyses, Iron Finance academic post-mortems, BIS bulletins on algorithmic stablecoins (2022–2023), d'Avernas et al., Li & Mayer, Gorton & Zhang, Hillion & Vermaelen, Cifuentes–Ferrucci–Shin. Any of them could contain an equivalent condition. d'Avernas et al. and Li & Mayer are the highest-priority checks.
- A Google Scholar forward-citation sweep of KMM (1906.02152) and LMS (w31160) for "price impact" + "governance token" was not done.
