# In-kind redemption, currency boards, and capacity markets as precedents for compute-denominated money with in-kind redemption

Scope: precedents for four mechanisms in the design. (1) Redemption is paid in the good itself (compute), so redemptions never force sales of the issuer's equity. (2) A capacity retainer works as an option premium. (3) Scarcity or congestion compensation is routed to whoever delivers. (4) Performance bonds are denominated in the good's own unit, and a uniform-price re-delivery auction sets the penalty for default.

Research date: 2026-11-27. About 22 searches and fetches. Most claims rest on primary documents (PJM, FERC, SEC, HKMA, IMF, SEM Committee) or on paper abstracts and landing pages. Where only a secondary summary was available, the bullet says so.

---

## Q1. In-kind creation and redemption (ETFs, mutual funds, physically backed gold) as an anti-run / anti-fire-sale device

### Takeaway
There is strong precedent that in-kind redemption moves liquidation cost off the issuer and onto the redeemer, and that this measurably reduces run-like outflows. The best evidence is Agarwal, Ren, Shen and Zhao (RFS 2023) for mutual funds and Shim and Todorov (BIS 2021) for bond ETFs. The precedent comes with a known failure mode. When the redemption basket is only a fraction of the portfolio, or the intermediary that takes delivery is balance-sheet constrained, the stress does not disappear. It shows up as a discount or dislocation on the claim (Koont, Ma, Pástor and Zeng; Pan and Zeng). In-kind redemption moves where a run lands. It does not remove the run.

### Cited Findings
- **Mutual funds: the right to redeem in kind reduces runs.** Funds that reserve the right to pay redemptions in securities have smaller outflows after poor performance. Data on actual in-kind payouts show these redemptions shift liquidation costs onto the redeeming investors, which limits run incentives. Citation: Agarwal, V., Ren, H., Shen, K., Zhao, H. (2023), "Redemption in Kind and Mutual Fund Liquidity Management," *Review of Financial Studies* 36(6): 2274–2318 — [IDEAS/RePEc](https://ideas.repec.org/a/oup/rfinst/v36y2023i6p2274-2318..html); [AEA 2022 conference listing](https://www.aeaweb.org/conference/2022/preliminary/paper/H5i33adH). (Read from the abstract and summary only, not the full text.)
- The dissertation version (Ren, Georgia State 2019) reports that in illiquid funds more likely to redeem in kind, investors show less run-like behaviour, and that in-kind redemption reduces the price pressure flows put on stocks. The stated cost is lower flow-performance sensitivity: investors discipline the manager less — [GSU ScholarWorks](https://scholarworks.gsu.edu/server/api/core/bitstreams/bc9356cb-8265-4188-b780-bd8dab9d3c32/content).
- **Bond ETFs: authorized participants (APs) buffer, so fire sales are avoided and the price absorbs the stress.** Shim, J.J. and Todorov, K. (2021), "ETFs, illiquid assets, and fire sales," BIS Working Paper No. 975, 3 Nov 2021 — [BIS](https://bis.org/publ/work975.htm); [PDF](https://www.bis.org/publ/work975.pdf).
  - Corporate bond ETFs use "fractional baskets." About 10% of holdings are in creation baskets and about 20% in redemption baskets. For equity and Treasury ETFs, baskets are close to 100% of holdings.
  - Bond ETFs held more than $1.2tn in early 2021.
  - Redemption baskets tilt toward shorter-duration, wider-spread bonds, so the fund hands its less liquid bonds to APs.
  - Fractional baskets produce persistent premiums and discounts.
  - In their model, APs buffer between the ETF and illiquid bonds and help prevent fire sales. The authors conclude ETFs "may manage illiquid assets more effectively than mutual funds" (paraphrase from the landing page).
- **Basket management is active, and it breaks down in stress.** Koont, N., Ma, Y., Pástor, Ľ., Zeng, Y. (2022), "Steering a Ship in Illiquid Waters: Active Management of Passive Funds," NBER WP 30039 — [NBER](https://www.nber.org/system/files/working_papers/w30039/revisions/w30039.rev0.pdf); [BFI](https://bfi.uchicago.edu/wp-content/uploads/2022/05/Steering-a-Ship-in-Illiquid-Waters.pdf).
  - Bond ETFs adjust baskets to correct portfolio imbalances.
  - Inclusion in a basket improves a bond's liquidity, except when creations and redemptions are sharply imbalanced.
  - In the March 2020 COVID selloff, net redemptions strained the liquidity of bonds concentrated in redemption baskets.
  - (From a search summary of the paper, not a full-text read.)
- **The intermediary taking delivery can be the weak link.** Pan, K. and Zeng, Y., "ETF Arbitrage under Liquidity Mismatch," ESRB Working Paper No. 59 (Dec 2017) — [ESRB PDF](https://www.esrb.europa.eu/pub/pdf/wp/esrb.wp59.en.pdf); [IDEAS](https://ideas.repec.org/p/qsh/wpaper/485311.html); [NBER conf. draft](https://conference.nber.org/conf_papers/f90967.pdf).
  - APs are both bond dealers and ETF arbitrageurs, and these roles conflict.
  - When the conflict is small, liquidity mismatch reduces arbitrage capacity.
  - When it is large, the dealer's inventory incentives distort arbitrage and produce large mispricing.
  - Liquidity mismatch "can reduce market efficiency and make these ETFs more fragile" (abstract, paraphrase).
- **Municipal bond ETFs in turmoil (2026).** A Brookings paper reports that the in-kind mechanism did not trigger fire sales in the underlying muni market. Selling pressure stayed largely in the ETF secondary market, which saw severe and prolonged price dislocations — [Brookings, July 2026](https://www.brookings.edu/wp-content/uploads/2026/07/Stress_Tested__Municipal_Bond_ETFs_During_Market_Turmoil__Paper_.pdf). (From a search snippet; authors and figures not verified.)
- **Regulation: SEC Rule 6c-11 ("ETF Rule"), adopted 26 Sep 2019.** ETFs relying on the rule may use "custom baskets," meaning baskets that are not a pro-rata slice of the portfolio or that differ from the day's initial basket, subject to written policies and procedures — [SEC press release 2019-190](https://www.sec.gov/news/press-release/2019-190).
- **Tax side of in-kind redemption.** Under IRC §852(b)(6), a RIC recognises no gain when it distributes appreciated securities in redemption. ETFs therefore shed their lowest-basis lots to APs. A Columbia Business Law Review note reports a rise in "heartbeat trades" after Rule 6c-11 and discusses the 2021 Wyden draft to repeal §852(b)(6) — [CBLR](https://journals.library.columbia.edu/index.php/CBLR/announcement/view/497). (Student note, secondary.)
- **Physically backed gold, institutional-only redemption (SPDR Gold Trust, GLD).** Shares can be redeemed only by or through an Authorized Participant, and only in Baskets of 100,000 shares. The trustee does not deal with the public, and redemption delivers gold (loco London or Zurich) to the AP — [GLD FAQ Jan 2026](https://files.spdrgoldshares.com/spdr-cms/2026-03/GLD-FAQs-January-2026.pdf); [SPDR Gold Trust prospectus](https://prd-ams.ssga.com/library-content/pdfs/etf/us/SPDR_GOLD_TRUST_PROSPECTUS.pdf).
- **Physically backed gold, holder-level physical redemption (Sprott Physical Gold Trust, PHYS).** Unitholders can redeem monthly for physical gold if they hold enough units to equal one London Good Delivery bar (about 400 oz). Delivery is by armoured carrier, not to residential addresses. Cash redemption is also offered, subject to limits — [Sprott how-to-redeem](https://sprott.com/investment-strategies/physical-bullion-trusts/how-to-redeem/); [PHYS AIF on EDGAR](https://www.sec.gov/Archives/edgar/data/1477049/000199937125002923/ex99-5.htm).
- **A related anti-run tool that is not in-kind.** Capponi and Glasserman propose swing pricing to break the fire-sale and fund-run feedback loop, which is a different way of charging redeemers their liquidation cost — [OFR WP 18-04](https://www.financialresearch.gov/working-papers/files/OFRwp-18-04_Swing-Pricing-for-Mutual-Funds.pdf).

### Inferences
- The mechanism in Agarwal et al. matches the design's claim. If the redeemer receives the good itself, the issuer never sells anything, so there is no first-mover advantage from front-running the issuer's liquidation. The literature supports the claim as stated: in-kind redemption removes forced sales by the issuer.
- The ETF literature names the residual risk the design must address. In-kind redemption moves the liquidity problem to the redeemer and the secondary market. For compute, that means a redeemer who receives compute it cannot use immediately must resell it. The compute spot price, or the token's discount to par, then absorbs the run (Shim and Todorov; Koont et al.; Brookings muni ETFs). The paper should not claim run-immunity. It should claim that the run is moved off the issuer's balance sheet.
- Fractional baskets in bond ETFs have a direct analogue. If redemption delivers only a subset of capacity types (some GPU classes, regions or latency tiers), that is a fractional basket, and the issuer can steer which capacity it hands out, as Koont et al. document. A uniform, fungible compute unit avoids this. Heterogeneous compute reintroduces it.
- GLD and PHYS mark the two ends of a design axis. GLD redeems only through APs in large blocks. PHYS lets holders redeem above a minimum size. The design should say where it sits, because restricting redemption to intermediaries brings in the Pan and Zeng intermediary-conflict risk.
- Compute is a perishable, non-storable flow good, unlike gold or bonds. Redemption in compute is closer to redeeming a claim on *future delivery* than on *held inventory*. That is why the capacity-market literature (Q3) is the more relevant precedent for the delivery side.

### Gaps
- Not read in full text: Agarwal et al. (2023), Koont et al. (2022), and the Brookings 2026 muni paper. Effect sizes, such as the reduction in outflow-performance sensitivity, are not extracted.
- The SEC Rule 6c-11 adopting release (Release No. 33-10695) was not read directly. The custom-basket description comes from the press release.
- No study found that quantifies gold ETF physical redemption behaviour during a run.
- Current status of §852(b)(6) repeal proposals (as of 2026) is not verified.

---

## Q2. Currency boards: runs and reserve composition (Hong Kong LERS, Argentina convertibility)

### Takeaway
A currency board guarantees conversion of the *monetary base*, not of bank deposits, at a fixed rate into a reserve asset held at or above 100%. Hong Kong shows that a board with full-quality foreign reserves (backing ratio about 110%) and automatic interest-rate adjustment survives. Argentina 1991–2001 shows that convertibility fails when the run hits claims beyond the backed base (deposits) and when sovereign fiscal stress, not reserve coverage of the base, is the binding problem. The result was a deposit freeze, default and abandonment of the peg.

### Cited Findings
- **The HK LERS mechanism.** The HKMA's strong-side Convertibility Undertaking (CU) is to sell HKD at 7.75 per USD, and the weak-side CU is to buy HKD at 7.85 per USD. A triggered CU changes the Aggregate Balance, which moves HKD interest rates and pushes the rate back into the band — [HKMA "How does the LERS work?"](https://www.hkma.gov.hk/eng/key-functions/money/linked-exchange-rate-system/how-does-the-lers-work/); [HKMA Annual Report 2024, Monetary Stability](https://www.hkma.gov.hk/media/eng/publication-and-research/annual-report/2024/14_Monetary_Stability.pdf).
- The strong-side CU at 7.75 was added in 2005, and the weak-side CU was moved from 7.80 to 7.85 to make the band symmetric around 7.80 — [HKMA milestones](https://www.hkma.gov.hk/eng/key-functions/money/linked-exchange-rate-system/milestones-of-monetary-reform/).
- **HK reserve backing.**
  - The monetary base must be backed at least 100% by USD reserves in the Exchange Fund — [HKMA AR 2023](https://www.hkma.gov.hk/media/eng/publication-and-research/annual-report/2023/14_Monetary_Stability.pdf).
  - The Backing Ratio was 110.73% at end-2023. It reached 112.65% on 10 Sep 2024, above the 112.5% Upper Trigger Level — [HKMA AR 2024](https://www.hkma.gov.hk/media/eng/publication-and-research/annual-report/2024/14_Monetary_Stability.pdf).
  - It was 109.56% at end-2024 — [HKMA AR 2025](https://www.hkma.gov.hk/media/eng/publication-and-research/annual-report/2025/14_Monetary_Stability.pdf).
- **Argentina convertibility (1991).** The plan pegged the peso to the USD at par in a "currency board-like arrangement" that tightly limited money creation. The IMF Independent Evaluation Office describes the end in Dec 2001–Jan 2002 as "a partial deposit freeze, a partial default on public debt, and an abandonment of the fixed exchange rate," followed by an output collapse — [IMF IEO, The IMF and Argentina, 1991–2001 (2004)](https://www.imf.org/external/np/ieo/2003/arg/); [IEO report PDF](https://ieo.imf.org/-/media/IEO/Files/evaluations/completed/07-28-2004-report-on-the-evaluation-of-the-role-of-the-imf-in-argentina-1991-2001/07292004report.ashx).
- **Argentina run dynamics (2001).**
  - From March 2001, concerns about business solvency, banks' rising exposure to the public sector, and fear of government seizure of deposits triggered a protracted run.
  - By November 2001, peso deposits had fallen by more than one-third and dollar deposits by about one-tenth.
  - On 1 Dec 2001 (the "corralito"), withdrawals were limited to 250 pesos or USD per week per account holder.
  - Source: [Yale Program on Financial Stability, "Argentina: National bank holidays 2001"](https://newbagehot.yale.edu/docs/argentina-national-bank-holidays-2001).
- IMF working-paper literature attributes part of the collapse to fiscal factors and rising government debt — [IMF WP/06/42](https://www.imf.org/external/pubs/ft/wp/2006/wp0642.pdf). (Snippet only, not read in full.)

### Inferences
- The currency-board lesson for the design is about *what is backed* and *what the reserve is*.
  - HK works because the reserve (USD assets) is external to the issuer and of higher quality than the liability.
  - Argentina failed because the system's real liabilities (dollar and peso deposits) far exceeded the backed base, and because bank and reserve exposure to the sovereign tied convertibility to sovereign solvency.
- In the design, the "reserve" is the issuer's own committed capacity, a claim on suppliers' future delivery. That is closer to Argentina's correlated-reserve problem than to Hong Kong's external reserve. Redeeming in the good protects against the *issuer's* forced sale. It does not protect against the *suppliers'* correlated failure to deliver. That risk is the subject of Q3 (Elliott).
- HK's CU band (7.75–7.85) and automatic interest-rate adjustment through the Aggregate Balance are a working example of a two-sided convertibility commitment. They suggest the design could define both a redemption (weak-side) and an issuance (strong-side) commitment against compute.

### Gaps
- Did not find primary data on the composition of the BCRA's reserves in 2001. In particular, the share of Argentine-government USD bonds counted as backing was not verified, so that claim is not made here.
- Did not retrieve the IEO's box "Was the Convertibility Regime Viable?" verbatim.
- No academic paper on currency boards with in-kind (commodity) redemption was found.

---

## Q3. Capacity markets: capacity payments as pricing of a delivery option; penalties; Winter Storm Elliott

### Takeaway
The electricity literature explicitly models capacity payments as the premium on a call option. In the "reliability option" design (Vázquez, Rivier and Pérez-Arriaga 2002; Cramton and Stoft 2008; Ireland's I-SEM since 2018), the supplier is paid a fixed premium per MW and must pay back (market price − strike) whenever prices exceed the strike, whether or not it delivered. PJM's Capacity Performance is the penalty-based counterpart. Non-performers pay a charge pegged to Net CONE, and the charge is redistributed as bonus payments to over-performers. Winter Storm Elliott (23–25 Dec 2022) is the canonical correlated-stress test:
- About $1.8bn in non-performance charges, about 45% of the year's roughly $4bn capacity revenue.
- About 750 resources charged, at 83% of their capacity revenue.
- Settled at about $1.25bn, a 31.7% uniform cut.
- About 24% of capacity was forced out at peak, about 70% of it gas.

### Cited Findings
**Reliability options (call-option framing)**
- **Vázquez, C., Rivier, M., Pérez-Arriaga, I.J. (2002), "A market approach to long-term security of supply," *IEEE Transactions on Power Systems* 17(2): 349–357, DOI 10.1109/TPWRS.2002.1007903** — [Comillas IIT](https://www.iit.comillas.edu/publicacion/info_revista/en/3/publicacion/revista/en/104/A%20market%20approach%20to%20long-term%20security%20of%20supply).
  - Reliability contracts based on financial call options are auctioned, so price and allocation across plants are set competitively.
  - The stated aims are to stabilise generator income, give a clear incentive for new investment, and keep regulatory intervention to a minimum.
  - Note: this paper is in IEEE TPWRS, not *The Energy Journal*.
- **Batlle, C., Vázquez, C., Rivier, M., Pérez-Arriaga, I.J. (2007), "Enhancing power supply adequacy in Spain: Migrating from capacity payments to reliability options," *Energy Policy* 35(9): 4545–4554, DOI 10.1016/j.enpol.2007.04.002** — [PDF](https://pascua.iit.comillas.edu/batlle/Docs/2006%20Enhancing%20power%20supply%20adequacy%20in%20Spain%20Migrating%20from%20capacity%20payments%20to%20reliability%20options%20_%20Batlle.pdf). It proposes reliability options that guarantee a minimum reserve margin and give strong availability incentives when supply is likely to be short.
- **Cramton, P., Stoft, S. (2008), "Forward Reliability Markets: Less Risk, Less Market Power, More Efficiency," *Utilities Policy* 16(3): 194–201** — [UMD PDF](https://www.econ.umd.edu/sites/www.econ.umd.edu/files/pubs/cramton-stoft-forward-reliability-markets.pdf); [RePEc](https://econpapers.repec.org/RePEc:eee:juipol:v:16:y:2008:i:3:p:194-201).
  - New entry is coordinated by forward procurement of reliability options: "physical capacity bundled with a financial option to supply energy above a strike price."
  - Capacity is priced in an annual auction from the bids of competitive new entrants.
  - Market power is addressed by not letting existing supply set the capacity price.
- Related: Cramton, Ockenfels and Stoft, "Capacity Market Fundamentals" — [UMD PDF](https://www.econ.umd.edu/sites/www.econ.umd.edu/files/pubs/cramton-ockenfels-stoft-capacity-market-fundamentals.pdf). Cramton and Ockenfels, "Economics and design of capacity markets," which notes the marginal capacity price may be set by the going-forward cost of aging capacity needed to stay online above the strike — [UMD PDF](https://www.econ.umd.edu/sites/www.econ.umd.edu/files/pubs/cramton-ockenfels-economics-and-design-of-capacity-markets.pdf).
- **Ireland and Northern Ireland I-SEM capacity remuneration mechanism (SEM Committee).**
  - Capacity providers receive a per-MW option fee and pay per-MWh "difference payments" when the market price exceeds the Reliability Option strike price.
  - Suppliers (load) fund the option fees and receive the difference payments, which gives them a full hedge above the strike.
  - Interconnectors make difference payments arising from technical failure of their asset.
  - Sources: [SEM-15-103 CRM Decision 1](https://semcommittee.com/files/semcommittee/media-files/SEM-15-103%20CRM%20Decision%201_0.pdf); [SEM-16-022 CRM Detailed Design Decision 2](https://semcommittee.com/files/semcommittee/media-files/SEM-16-022%20I%20SEM%20CRM%20Detailed%20Design%20Decision%20Paper%202.pdf); [SEMO training: implications of I-SEM decision](https://www.sem-o.com/training/modules/cm-imb-credit-risk/Implications-of-I-SEM-Decision.pdf).
- Pricing literature on reliability options under different price regimes (Italy context) — [Politecnico di Milano](https://re.public.polimi.it/retrieve/b8aad08a-302c-4538-b6d2-af8fe890eba5/Pricing%20Reliability%20Options%20under%20different%20electricity%20prices%27%20regimes.pdf). A 2024 Comillas preprint, "Reliability options: regulatory recommendations for the next generation of capacity remuneration mechanisms" — [Comillas IIT-24-018R](https://www.iit.comillas.edu/documentacion/revista/IIT-24-018R_preprint/Reliability%20options:%20regulatory%20recommendations%20for%20the%20next%20generation%20of%20capacity%20remuneration%20mechanisms.pdf). (Located only. Neither paper was read.)

**PJM Capacity Performance: penalty design**
- **Original charge rate (2016 design):** Non-Performance Charge Rate ($/MWh) = Net CONE × 365 days / 30 hours, by LDA — [PJM URMSTF 2016-05-04 item 06a](https://pjm.com/-/media/committees-groups/task-forces/urmstf/20160504/20160504-item-06a-non-performance-assessment-example-of-imbalanced-charge-and-bonus-payment-rates.ashx).
  - In words: a resource that misses about 30 hours of emergency performance forfeits a full year of Net CONE-equivalent revenue.
  - A 2018 balancing-ratio proposal replaced the 30 h with projected PAIs, floored at 180 intervals (15 h) — [PJM MIC 2018-08-08 item 02b1](https://pjm.com/-/media/committees-groups/committees/mic/20180808/20180808-item-02b1-balancing-ratio-proposal-b-manual-18-revisions.ashx).
- **Stop-loss:** an annual cap of 1.5 × Net CONE (OATT Att. DD §10A(f)). In 2023 stakeholders proposed alternatives: BRA clearing price in place of Net CONE with a 1.5× stop-loss, and an IMM proposal of 2× the BRA clearing price — [PJM MRC 2023-04-26 alt. proposal](https://datasnapshot.pjm.com/-/media/committees-groups/committees/mrc/2023/20230426/20230426-item-05b---1-capacity-performance-penalty-rate---alternative-proposal.ashx); [LS Power issue charge](https://pjm.com/-/media/committees-groups/committees/mrc/2023/20230501-info/item-02---1-ls-power-issue-charge-quick-fix-cp-penalty-stop-loss-emergency-action-changes.ashx).
- **Uniform rate (2026/27 onward):** PJM proposed a single charge rate across all LDAs at RTO Net CONE, because some LDAs had Net CONE of $0/MW-day. A June 2026 FERC filing (ER26-2319) applies the §10A(e) rate to Load Response non-curtailment charges, at 50% of shortfall × rate — [FERC/PJM ER26-2319, 2026-06-26](https://www.pjm.com/pjmfiles/directory/etariff/FercOrders/8851/20260626-er26-2319-000.pdf); [AMP comments 2025](https://amppartners.org/docs/default-source/regulatory-legislative-comments/Regulatory/2025/amp-comments-on-pjm-proposal-to-modify-rpm.pdf?sfvrsn=0). (From search summaries. The final adopted tariff text was not read.)
- **Bonus redistribution:** non-performance charges paid by under-performers are paid out as performance (bonus) payments to over-performers — [PJM Inside Lines, 20 Dec 2023](https://insidelines.pjm.com/ferc-approves-winter-storm-elliott-settlement-agreement/).

**Winter Storm Elliott (23–25 Dec 2022): the correlated-stress case**
- **Dates and events:** the storm hit PJM 23–25 Dec 2022. A DOE §202(c) emergency order was issued on 24 Dec 2022, and PJM's Event Analysis and Recommendation Report was published 17 Jul 2023 — [PJM Winter Storm Elliott page](https://www.pjm.com/markets-and-operations/winter-storm-elliott).
- **Scale (pre-settlement estimate):** PJM estimated $1bn–$2bn in aggregate non-performance charges across **277 five-minute Performance Assessment Intervals** (about 23 hours) — [PJM FERC filing ER23-1038, 2 Feb 2023](https://pjm.com/directory/etariff/FercDockets/7089/20230202-er23-1038-000.pdf).
- **Charges (from the July 2023 report):**
  - About **$1.8bn** in non-performance charges, about **45% of nearly $4bn** in capacity revenue for the 2022/23 capacity year.
  - About **750 resources** charged, whose charges equalled **83% of the roughly $2.2bn** in capacity payments they earned that year.
  - Source: [Utility Dive, 18 Jul 2023](https://www.utilitydive.com/news/pjm-winter-storm-elliott-report-gas-generation/688217/).
- **Outages:**
  - At peak, about **24% of PJM generating capacity** was unexpectedly offline, and **gas plants were about 70% of unplanned outages** — [Utility Dive](https://www.utilitydive.com/news/pjm-winter-storm-elliott-report-gas-generation/688217/); [NRDC](https://www.nrdc.org/bio/dana-ammann/winter-storm-elliott-report-highlights-risk-natural-gas-failures).
  - Most outages were cold-related equipment failures, and lack of gas supply also contributed.
  - Forced outages peaked at about 46,000 MW per PJM Inside Lines. Another PJM piece cites 34,500 MW. The two figures appear to measure different things or different times and were not reconciled.
- **Demand response:**
  - Curtailment service providers said they could cut 4,336 MW on 23 Dec and 7,400 MW on 24 Dec.
  - They delivered about 1,100 MW and 2,400 MW — [Utility Dive](https://www.utilitydive.com/news/pjm-winter-storm-elliott-report-gas-generation/688217/).
- **Bonus pool by megawatt share:**
  - By resource type: generation 80%, net imports 10%, energy efficiency 5%, demand response and price-responsive demand 5%.
  - Within generation, by fuel: nuclear 34.5%, gas 29.2%, coal 17.3%, wind 13.7% — [Utility Dive](https://www.utilitydive.com/news/pjm-winter-storm-elliott-report-gas-generation/688217/).
- **Accreditation response:** estimated 2026/27 winter accreditation is 78% for the thermal fleet, 76% for gas combined cycle and 63% for combustion turbines — [Utility Dive](https://www.utilitydive.com/news/pjm-winter-storm-elliott-report-gas-generation/688217/).
- **Settlement:**
  - PJM and 81 other parties settled all complaints. FERC approved it on 19 Dec 2023.
  - Charges were cut from about $1.8bn to about $1.25bn, a **uniform 31.7% reduction** across all intervals and all participants **except those in bankruptcy**.
  - Bonus payments were reduced correspondingly.
  - Sources: [PJM Inside Lines](https://insidelines.pjm.com/ferc-approves-winter-storm-elliott-settlement-agreement/); [Utility Dive](https://utilitydive.com/news/pjm-calpine-talen-winter-storm-elliott-penalties-settlement-agreement-ferc/695296); [APPA](https://www.publicpower.org/periodical/article/ferc-approves-winter-storm-elliott-settlement-agreement).
  - A later PJM presentation reports over $1.25bn assessed and **95.2% collected** (search snippet; not opened) — [PJM RMC 2024-04-24](https://ftp.pjm.com/-/media/committees-groups/committees/rmc/2024/20240424/20240424-informational-only---performance-assessment-interval-settlements.ashx).
- **Payment terms and defaults:**
  - Sellers could spread charges over the remaining monthly bills or over nine bills, with an election due by 17 Mar 2023 — [PJM ER23-1038](https://pjm.com/directory/etariff/FercDockets/7089/20230202-er23-1038-000.pdf).
  - GenOn subsidiary Heritage Power Marketing, in bankruptcy, owed PJM $29.3m in Elliott charges per a bankruptcy-court claim — [Utility Dive](https://www.utilitydive.com/news/pjm-winter-storm-elliott-complaints-settlement-ferc-genon-heritage-bankruptcy/692678/).

### Inferences
- **The capacity retainer as an option premium has direct precedent.** Reliability options (Vázquez et al. 2002; Cramton and Stoft 2008; I-SEM) are exactly "premium paid for a delivery commitment, with payback above strike." The design's retainer is the premium. Its re-delivery penalty corresponds to the RO difference payment, or to PJM's non-performance charge.
- **There is precedent for routing scarcity compensation to deliverers.** PJM sends non-performance charges to over-performers as bonus payments. I-SEM sends difference payments to load, which is a different recipient. The design's "congestion compensation routed to deliverers" is the PJM-style choice, so the paper should cite PJM CP specifically and contrast it with I-SEM.
- **Elliott is the key cautionary data point for correlated default.**
  - A single 23-hour event produced penalties of 83% of a year's capacity revenue for the affected resources, and 45% system-wide.
  - Penalties were then cut 31.7% by negotiated settlement, with carve-outs for bankrupt participants.
  - Collection was about 95%, not 100%.
  - Lesson: penalty-based enforcement under correlated stress is (a) capped in practice by stop-losses and settlements, (b) subject to counterparty default, and (c) politically renegotiated.
- **Bonds in the good's own unit address part of the Elliott problem.** Collateral in the good's own unit (compute-denominated performance bonds) avoids the mismatch of collecting dollar penalties from insolvent suppliers. It does not fix correlated non-delivery: if everyone fails at once, there is nobody to re-deliver. The paper should acknowledge this explicitly.
- **The re-delivery auction penalty is a market-set version of PJM's administrative rate.**
  - PJM's charge rate is set administratively from Net CONE (an estimated entry cost). PJM later debated pegging it to the BRA clearing price, and then moved to a uniform RTO Net CONE.
  - The design sets the penalty from a uniform-price re-delivery auction instead: the default penalty equals the actual market cost of replacement.
  - This resembles the "secondary market" or "hybrid" replacement approach in I-SEM design papers more than PJM's administrative rate. That is a real point of differentiation, but it raises a thin-market question in stress. Elliott-type events are exactly when replacement supply is scarce, and a uniform-price clearing price could spike.

### Gaps
- The exact $/MWh non-performance charge rate during Elliott, by LDA, was not found. A widely quoted figure of about $3,500/MWh was **not verified** and is not used.
- PJM's FERC settlement FAQ PDF was image-only and unreadable, so the installment and bonus-reallocation mechanics were not extracted from it.
- Italy's reliability option ("Mercato della capacità," Terna) was not researched in detail: strike-price rule, first auctions in 2019, penalty design.
- I-SEM post-2018 non-delivery events and termination charges were not researched. The SEM documents cited date from 2015–2016.
- Peak forced-outage MW conflicts between sources (46,000 MW vs 34,500 MW) and is unreconciled.

---

## Q4. Prior work combining in-kind redemption with capacity-backed issuance (novelty check)

### Takeaway
No academic or regulatory work was found that combines (a) money or claims redeemable in a non-storable produced good with (b) capacity-market-style delivery enforcement (retainer as option premium, scarcity payments to deliverers, own-unit bonds, auction-set default penalty). The closest artefacts are crypto-vendor GPU-backed "stablecoins" and an arXiv paper on AI token futures. Neither includes capacity-market enforcement.

### Cited Findings
- **USDAI (GPU.NET):**
  - Vendor docs describe 1 USDAI = $1 worth of compute on the GPU.NET Dapp.
  - Holders can burn USDAI to redeem GPU compute credits, with withdrawal "depending on pool liquidity."
  - The peg is to USD value of compute, not to a compute unit.
  - Sources: [USDAI docs](https://usdai.gitbook.io/usdai/usdai-mechanics); [USDAI governance page](https://usdai.gitbook.io/usdai/governance-and-community/publish-your-docs-1). (Issuer's own claims.)
- **USD.AI commentary:** a Substack opinion piece argues GPU-backed stablecoins look like securities under the Howey test — [Lex Substack](https://lex.substack.com/p/ai-gpu-backed-stablecoins-blend-ai). (Opinion, not legal analysis.)
- **Xing, Y. (Mar 2026), "AI Token Futures Market: Commoditization of Compute and Derivatives Contract Design," arXiv 2603.21690.** It treats inference tokens as a commodity and designs futures contracts. In simulation, token futures reduce enterprise compute-cost volatility by 62–78% under a demand-explosion scenario. It does not propose redeemable money — [arXiv](https://arxiv.org/html/2603.21690).
- **arXiv 2406.19261:** a "Global Compute Exchange" utility-token proposal covering compute-hour commoditisation and token collateral — [arXiv](https://arxiv.org/pdf/2406.19261.pdf).
- **HackMD design note:** an informal note sketches three pegs (a fixed compute unit, USD-pegged with an oracle, and inference-pegged with periodic repricing) and suggests "compute credit" rather than "stablecoin" — [HackMD](https://hackmd.io/CQ5oyGtNR1ivXp-sB7eVGQ.md). (Informal, not peer-reviewed.)

### Inferences
- On the evidence found, the combination appears novel. In-kind redemption (mutual fund, ETF and gold-trust precedent), reliability-option and capacity-performance enforcement, and own-unit collateral each have mature literatures, but they have not been joined.
- The novelty claim should be scoped carefully. Each component has strong precedent, and the paper should cite that precedent. The contribution is the combination, and the specific substitution of a market-clearing re-delivery auction for an administrative (Net CONE-based) penalty rate.
- USDAI is a useful contrast:
  - It redeems in compute but pegs to USD value.
  - Its redemption depends on "pool liquidity," which is the very fire-sale and queue dependency the design avoids.
  - It has no delivery-enforcement layer.

### Gaps
- Only one targeted search was run on prior compute-money work. A systematic search of SSRN, NBER and Google Scholar was not done for:
  - "commodity-reserve currency" (the Graham and Kaldor commodity-reserve proposals are classic precedents and were not researched here)
  - "labour notes" and "energy currency" proposals
  - "redeemable in service" (e.g. airline miles, prepaid capacity)
- The legal and regulatory classification of compute-redeemable tokens was not researched beyond one opinion piece.
