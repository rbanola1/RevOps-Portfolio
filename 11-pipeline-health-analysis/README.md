# 11 | Pipeline Health Analysis: Conversion, Ageing, Coverage and Stalled Deals

**Fictional company:** RB Tech · **All data is synthetic**

![Pipeline health dashboard](charts/pipeline_health_dashboard.png)

## At a glance
```mermaid
flowchart LR
    A["Pipeline total hid idle deals and unused records"] --> B["Conversion, ageing, coverage and a stalled list"] --> C["Coverage 2.1x to 3.2x, wins up a third from the same leads"]
    classDef p fill:#EEF0F3,stroke:#9AA5B1,color:#222
    classDef b fill:#DCE8F7,stroke:#2B5C9E,color:#222
    classDef r fill:#CFE9E3,stroke:#2A9D8F,color:#222
    class A p
    class B b
    class C r
```

## The story in STAR
- **Starting point:** The pipeline report was one total open value. Nobody looked at whether deals were moving, and most new records got a single touch and were forgotten.
- **Situation:** The pipeline report showed one total, hiding idle deals and a CRM full of records nobody worked.
- **Task:** Show whether deals and records are moving, define the sales funnel and its factors, and make sure next quarter's quota is covered.
- **Action:** Used the Six Sigma DMAIC method: defined the funnel stages and what drives each one, measured conversion, speed and touches, found the root cause (records left idle after one touch), built conversion, ageing, coverage and stalled-deal views, and set weekly controls: an owner, a time limit and a touch target per station, plus idle-record alerts.
- **Result:** Pipeline coverage rose from 2.1x to 3.2x of next-quarter quota. From the same 12,000 records a year, the share worked rose from 44% to 73% and new customers rose from 284 to 384 (2.4% to 3.2% of records).

## The problem
The pipeline report showed one number: total open value. It said nothing about whether deals were moving, which sources produced wins, or whether next quarter's quota was actually covered. Leadership saw a healthy total while several deals had not been touched for weeks.

## What I built
A weekly pipeline-health view from CRM deal data with six measures:
1. **Stage conversion**: how many deals reach each stage, and the rate from one stage to the next.
2. **Open value versus weighted value** by stage, using stage probabilities agreed with sales.
3. **Coverage of next-quarter quota**, as reported and after removing stalled deals, against a 3x target.
4. **Time in stage versus benchmark** for each stage.
5. **Win rate by lead source**, to show where effort pays back.
6. **A stalled-deal list**: no activity for 21 days, or more than twice the benchmark time in stage, sorted by value for the weekly review.

## The sales funnel, its factors and Six Sigma
The funnel is Lead, MQL, SQL, Opportunity, Customer. Each step has its own factors (fit, intent, engagement, touches, speed, ownership, data quality, quote speed), and the improvement used the Six Sigma DMAIC method: define the measures, measure the baseline, analyse the vital few causes, improve scoring, routing and send discipline, then control with weekly reviews and alerts.
- Funnel, factors and DMAIC steps: [docs/sales_funnel_and_factors.md](docs/sales_funnel_and_factors.md)
- Diagrams: [diagrams/sales_funnel_factors.md](diagrams/sales_funnel_factors.md)
- The same method is used in the Green Belt project: [SixSigma_Green_Belt](https://github.com/rbanola1/SixSigma_Green_Belt)

## Sales pipeline structure (how the CRM is set up)
The weekly view sits on a defined lifecycle and four deal pipelines, written down in [docs/lifecycle_and_pipelines.md](docs/lifecycle_and_pipelines.md) and drawn in [diagrams/lifecycle_and_pipelines.md](diagrams/lifecycle_and_pipelines.md):
- **Lifecycle stages:** Lead, MQL, SQL, Opportunity, Customer. A new contact becomes a Lead automatically, a created deal makes its contact an Opportunity, and a closed-won deal makes it a Customer. MQL and SQL come from a combined score that uses **fit, intent and engagement**, not engagement alone, so the old engagement-only cut-offs of 15 and 30 no longer apply.
- **Three separate pipelines:** Catalogue products (low ticket), Custom projects (high ticket) and Free samples (no revenue), each with its own stages and closed-won point, all counted in the funnel.
- **Funnel history:** Lead, MQL and SQL are counted per contact from their stage-entry dates; Opportunity and Customer are counted per deal, so a deal with several contacts is not counted several times.
- **Qualified SQL:** an SQL that a rep has contacted and verified.

## What the synthetic data shows (2,600 deals and 12,000 records in one year)
| Finding | Evidence |
|---|---|
| Coverage now clears the target | Open pipeline of about $2.45M is 3.2x the Q1 quota ($760K, seasonally the slowest quarter) against a 3x target, up from 2.1x in Q2. The stalled list (about $455K) is the weekly to-do: clearing it is what keeps coverage above 3x |
| The funnel moves | 73% to 83% of deals move up at each stage; overall win rate is 40% of closed deals (873 wins a year, in line with 850 catalogue orders plus custom projects) |
| Source decides the outcome | Existing customers win 64% of the time; distributor referrals 40%; ICP-matched lead databases 28%; trade shows 28%; inbound web 24%; outbound sequences 21% |
| Effort climbs with the result | About 2 touches on an idle record, about 16 on a record that became a deal and about 31 on one that was won, so touches are worth managing |
| More of the line is used | Worked 44% to 73%, qualified 13.5% to 18.3%, deal created 8.5% to 12.6%, won 2.4% to 3.2% |

**In plain words:** coverage means "do the open deals add up to enough to hit next quarter's target?" With a 3x rule, a $760K quarter needs about $2.3M in open deals, because not every deal closes. The pipeline went from 2.1x (not enough) to 3.2x (enough), mainly because records that used to sit after one email now get worked.

## The CRM as a factory
The core problem: the CRM was full of good raw material that was lying on the floor. Records were accurate and plentiful, but most never received enough touches to move anywhere. I treated the CRM like a production line: records are raw material, stages are stations, wins are finished goods, and an idle record is inventory that was bought and never used.

In the synthetic data, 12,000 ICP-matched records enter the CRM in a year. **Before** the controls, about a fifth were never touched and over a third were touched only once; 83% had three or fewer touches. The proof that touches matter: an idle record averaged about 2 touches, a record that became a deal about 16, and a closed-won record about 31. Trade-show records were the most idle.

The fix was operational: every station gets an owner, a time limit and a touch target (six touches in 21 days for an MQL), and idle inventory raises an alert. **After** the controls, with the same raw material:

| Station | Before | After |
|---|---|---|
| Touched at least once | 79% | 90% |
| Worked (follow-up attempts) | 44% | 73% |
| Qualified | 13.5% | 18.3% |
| Deal created | 8.5% | 12.6% |
| Won | 2.4% (284) | 3.2% (384) |

![CRM factory utilisation](charts/crm_factory_utilization.png)

See [diagrams/crm_factory.md](diagrams/crm_factory.md) for the before and after line.

## How the data is used
- **Weekly pipeline review:** start with the stalled list, then coverage, then new deals needed to reach 3x.
- **Lead-source planning:** the win-rate table feeds the reverse-funnel model in [project 03](../03-lead-gen-plan).
- **Forecast:** weighted pipeline by stage feeds the driver-based forecast in [project 08](../08-budget-forecast-pnl).

## Design decisions
1. **Coverage is shown twice**, with and without stalled deals, so the real gap is visible.
2. **Benchmarks come from won deals**: the median time won deals spent in each stage, not an opinion.
3. **One definition of stalled**, written down ([docs/stage_definitions.md](docs/stage_definitions.md)), so the rep, the manager and the report agree.
4. **Weighted value is a planning number**, never a promise; the forecast uses it with a range.

## Documents and diagrams
- [docs/sales_funnel_and_factors.md](docs/sales_funnel_and_factors.md) · [docs/lifecycle_and_pipelines.md](docs/lifecycle_and_pipelines.md) · [docs/stage_definitions.md](docs/stage_definitions.md) · [docs/weekly_review_routine.md](docs/weekly_review_routine.md)
- [diagrams/lifecycle_and_pipelines.md](diagrams/lifecycle_and_pipelines.md) · [diagrams/pipeline_review_flow.md](diagrams/pipeline_review_flow.md) · [diagrams/crm_factory.md](diagrams/crm_factory.md)

## Reproduce
```bash
pip install pandas numpy matplotlib
python scripts/pipeline_health.py    # writes data/*.csv and charts/pipeline_health_dashboard.png
```

## Skills shown
Pipeline analysis · stage-conversion funnels · coverage ratios · deal-ageing benchmarks · win-rate analysis by source · forecasting inputs · weekly review design · Python
