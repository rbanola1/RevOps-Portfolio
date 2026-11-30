"""Generate synthetic CRM data for RB Tech (fictional) and render the KPI dashboard.

Everything here is invented. Names, customers, prices and volumes do not belong to any real company.
Run:  python scripts/generate_data.py          (writes data/*.csv and charts/*.png)
Needs: pandas, numpy, matplotlib
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

SEED = 2026
ROOT = Path(__file__).resolve().parent.parent
DATA, CHARTS = ROOT / "data", ROOT / "charts"
DATA.mkdir(exist_ok=True)
CHARTS.mkdir(exist_ok=True)
rng = np.random.default_rng(SEED)

REPS = ["Avery Stone", "Jordan Pike", "Casey Lund", "Morgan Reyes"]
SOURCES = {  # name: (share of deals, relative win rate)
    "Field Sales Prospecting": (0.30, 1.0), "Large Conferences": (0.25, 0.9),
    "Inside Sales": (0.15, 0.5), "Inbound Organic": (0.10, 1.2),
    "Webinars": (0.08, 0.8), "Referral/Other": (0.07, 1.6), "Launch Campaigns": (0.05, 1.3),
}
PRODUCTS = {  # name: unit price (USD, invented)
    "Cell Line B 1x10^6": 600, "Cell Line A 1x10^6": 750,
    "Media Kit C": 1200, "Media Kit D": 270,
    "Compound Set 10mg": 100, "Growth Medium Kit": 199, "Custom Project": 50000,
}
CUSTOMERS = [f"{a} {b}" for a in ["Northbridge", "Lakeshore", "Summit", "Harbor", "Cedar", "Ridgeway",
                                  "Evergreen", "Bluestone", "Meridian", "Granite", "Willow", "Atlas"]
             for b in ["University", "Institute", "Biologics", "Therapeutics", "Research Labs"]]
SEGMENTS = ["Academia", "Biotech", "Pharma", "CRO", "Hospital", "Government", "Core Facility"]
REGIONS = {"United States": 0.78, "Americas (other)": 0.08, "Europe": 0.10, "APAC": 0.04}
STAGES = [("Discovery and Scoping", 0.15), ("Proposal/Quote Sent", 0.30),
          ("Verbal Commit", 0.60), ("Closed Won", 1.00), ("Closed Lost", 0.0)]
FORECAST = {"Discovery and Scoping": "PIPELINE", "Proposal/Quote Sent": "BEST_CASE",
            "Verbal Commit": "COMMIT", "Closed Won": "CLOSED", "Closed Lost": "LOST"}

# ---------- leads (contact level) ----------
# RB Tech model: 12,000 new ICP-matched leads a year, so about 10,000 from January to October.
# Lifecycle comes from the combined fit + engagement + intent score (0-100): MQL at 45, SQL at 65.
N_LEADS = 10000
created = pd.to_datetime("2026-01-01") + pd.to_timedelta(rng.integers(0, 300, N_LEADS), unit="D")
tier = rng.choice(["Lead", "MQL", "SQL"], N_LEADS, p=[.60, .20, .20])          # 40% reach MQL, half of those reach SQL
score = np.where(tier == "SQL", rng.integers(65, 101, N_LEADS),
                 np.where(tier == "MQL", rng.integers(45, 65, N_LEADS), rng.integers(0, 45, N_LEADS)))
leads = pd.DataFrame({
    "lead_id": [f"L{100000 + i}" for i in range(N_LEADS)],
    "created_date": created.date,
    "source": rng.choice(list(SOURCES), N_LEADS, p=[v[0] for v in SOURCES.values()]),
    "segment": rng.choice(SEGMENTS, N_LEADS, p=[.42, .22, .08, .10, .06, .06, .06]),
    "region": rng.choice(list(REGIONS), N_LEADS, p=list(REGIONS.values())),
    "lead_score": score,
})
leads["lifecycle_stage"] = np.select(
    [leads.lead_score >= 65, leads.lead_score >= 45], ["SQL", "MQL"], "Lead")
leads["in_sequence"] = rng.random(N_LEADS) < 0.38

# ---------- deals ----------
# New-logo deals are created from SQL contacts (about 70% of SQLs get a deal), so opportunities can never
# outnumber SQLs. Repeat orders from existing customers are added on top, as they do not pass through the lead funnel.
sql = leads[leads.lifecycle_stage == "SQL"]
new_logo = sql.sample(frac=0.70, random_state=SEED)
N_REPEAT = 900
d_created = list(pd.to_datetime(new_logo.created_date) + pd.to_timedelta(rng.integers(3, 21, len(new_logo)), unit="D"))
d_created += list(pd.to_datetime("2026-01-05") + pd.to_timedelta(rng.integers(0, 295, N_REPEAT), unit="D"))
src = list(new_logo.source) + ["Existing Customer"] * N_REPEAT
deal_type = ["New logo"] * len(new_logo) + ["Repeat"] * N_REPEAT
N_DEALS = len(src)
rows = []
for i in range(N_DEALS):
    prod = rng.choice(list(PRODUCTS), p=[.244, .173, .122, .152, .193, .101, .015])
    qty = int(rng.integers(1, 8)) if prod != "Custom Project" else 1
    amount = qty * PRODUCTS[prod] * (1 - rng.choice([0, 0, .05, .10]))
    pipeline = ("Custom projects" if prod == "Custom Project"
                else "Free samples" if rng.random() < .085 else "Catalogue products")
    if prod == "Custom Project":
        win_p = 0.28
    elif deal_type[i] == "Repeat":
        win_p = 0.55
    else:
        win_p = 0.31 * SOURCES[src[i]][1]
    r = rng.random()
    stage = ("Closed Won" if r < win_p else "Closed Lost" if r < win_p + (1 - win_p) * .80
             else str(rng.choice([s for s, _ in STAGES[:3]], p=[.4, .4, .2])))
    cycle = int(np.clip(rng.normal(35 if pipeline == "Catalogue products" else 25, 12), 3, 120))
    close = d_created[i] + pd.Timedelta(days=cycle)
    if close > pd.Timestamp("2026-10-31") and stage in ("Closed Won", "Closed Lost"):
        stage = str(rng.choice(["Proposal/Quote Sent", "Verbal Commit"]))   # not decided yet on the report date
    if pipeline == "Free samples":
        amount = 0
    if prod == "Custom Project":  # large, slow deals billed as deposit plus milestones
        amount = float(rng.choice([120000, 135000, 150000, 165000, 180000]))
    rows.append(dict(
        deal_id=f"D{5000 + i}", deal_name=f"{rng.choice(CUSTOMERS)} - {prod}",
        owner=rng.choice(REPS, p=[.30, .27, .23, .20]), pipeline=pipeline, product=prod, quantity=qty,
        amount=round(float(amount), 2), deal_source=src[i], deal_type=deal_type[i], stage=stage,
        forecast_category=FORECAST[stage], create_date=d_created[i].date(),
        close_date=close.date(), sales_cycle_days=cycle,
        region=rng.choice(list(REGIONS), p=list(REGIONS.values()))))
deals = pd.DataFrame(rows)
deals["weighted_amount"] = deals.amount * deals.stage.map(dict(STAGES))
# a few deliberately incomplete records so the data-quality check has something to catch
deals.loc[rng.choice(N_DEALS, 4, replace=False), "product"] = ""
won = deals[(deals.stage == "Closed Won") & (deals.pipeline != "Free samples")].copy()
won["close_month"] = pd.to_datetime(won.close_date).dt.to_period("M").astype(str)
won["close_quarter"] = "Q" + pd.to_datetime(won.close_date).dt.quarter.astype(str)

# ---------- support tickets ----------
N_T = 2000  # about 2,400 tickets a year, so about 2,000 from January to October
tickets = pd.DataFrame({
    "ticket_id": [f"T{9000 + i}" for i in range(N_T)],
    "category": rng.choice(["Spam", "Pre-sale Support", "Order/Shipping", "Troubleshooting",
                            "Documentation Request", "Large-scale/Custom Order Request", "Accounting"],
                           N_T, p=[.5, .14, .10, .07, .06, .08, .05]),
    "owner": rng.choice(REPS + ["Ops Lead"], N_T, p=[.075, .075, .075, .075, .7]),
})
tickets["days_to_close"] = np.where(tickets.category == "Spam", rng.exponential(1, N_T),
                                    rng.gamma(2, 0.9, N_T)).round(1)   # matches the service desk in project 06 (about 1.8 days)
tickets["stage"] = "Closed"

# ---------- weekly activity ----------
weeks = pd.date_range("2026-01-05", periods=44, freq="W-MON")
activity = pd.DataFrame([dict(week=w.date(), rep=r,
                              emails_sent=int(rng.gamma(4, 18)), contacts_added=int(rng.gamma(2, 10)),
                              tasks_created=int(rng.gamma(2, 4)), meetings=int(rng.poisson(2)))
                         for w in weeks for r in REPS])
activity["emails_sent"] *= np.where(activity.rep == REPS[0], 2, 1)

for name, df in {"leads": leads, "deals": deals, "closed_won": won, "tickets": tickets,
                 "weekly_activity": activity}.items():
    df.to_csv(DATA / f"{name}.csv", index=False)

# ---------- KPIs ----------
stage_cnt = leads.lifecycle_stage.value_counts()
# Funnel counts are cumulative (an SQL is also counted as an MQL). Opportunity and Customer count new-logo deals only,
# because repeat orders from existing customers never pass through the lead funnel.
n_lead, n_mql, n_sql = len(leads), int((leads.lead_score >= 45).sum()), int((leads.lead_score >= 65).sum())
nl = deals[deals.deal_type == "New logo"]
n_opp = len(nl)
n_cust = int(((nl.stage == "Closed Won") & (nl.pipeline != "Free samples")).sum())
kpi = {
    "revenue_ytd": round(won.amount.sum(), 2), "orders": len(won),
    "catalogue_orders": int((won.pipeline == "Catalogue products").sum()),
    "avg_catalogue_order_value": round(won[won.pipeline == "Catalogue products"].amount.mean(), 2),
    "custom_projects_won": int((won.pipeline == "Custom projects").sum()),
    "avg_sales_cycle_days": round(deals[deals.pipeline == "Catalogue products"].sales_cycle_days.mean(), 1),
    "win_rate": round(len(won) / max(((deals.stage.isin(["Closed Won", "Closed Lost"])) & (deals.pipeline != "Free samples")).sum(), 1), 3),
    "open_pipeline": round(deals[~deals.stage.isin(["Closed Won", "Closed Lost"])].amount.sum(), 2),
    "weighted_forecast": round(deals[~deals.stage.isin(["Closed Won", "Closed Lost"])].weighted_amount.sum(), 2),
    "mql_to_sql": round(n_sql / n_mql, 4), "sql_to_opp": round(n_opp / n_sql, 4),
    "lead_to_customer": round(n_cust / n_lead, 5),
    "missing_product_on_deal": int((deals["product"] == "").sum()),
}
pd.Series(kpi).to_csv(DATA / "kpi_summary.csv", header=["value"])
print(pd.Series(kpi).to_string())

# ---------- charts ----------
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
BLUE, TEAL, GOLD, GREY = "#2B5C9E", "#2A9D8F", "#E9A23B", "#9AA5B1"
fig, ax = plt.subplots(2, 3, figsize=(16, 8.5))
fig.suptitle("RB Tech | Sales Performance & Ops KPIs (synthetic data)", fontsize=14, weight="bold")

m = won.groupby("close_month").amount.sum()
ax[0, 0].bar(m.index.str[-2:], m.values / 1000, color=BLUE)
ax[0, 0].set(title=f"Closed-won revenue by month  (YTD ${kpi['revenue_ytd']/1000:,.0f}K)", ylabel="$K")

r = won.groupby("owner").amount.sum().sort_values()
ax[0, 1].barh(r.index, r.values / 1000, color=TEAL)
ax[0, 1].set(title="Revenue by rep", xlabel="$K")

stages = ["Lead", "MQL", "SQL", "Opportunity", "Customer"]
vals = [n_lead, n_mql, n_sql, n_opp, n_cust]
ax[0, 2].barh(stages[::-1], vals[::-1], color=[GOLD, GOLD, BLUE, BLUE, BLUE][::-1])
for y, v in enumerate(vals[::-1]):
    ax[0, 2].text(v + max(vals) * .01, y, f"{v:,}", va="center")
ax[0, 2].set(title=f"New-logo funnel, Jan to Oct | lead to customer {kpi['lead_to_customer']:.1%}")

s = won.groupby("deal_source").amount.sum().sort_values()
ax[1, 0].barh(s.index, s.values / 1000, color=GOLD)
ax[1, 0].set(title="Closed-won revenue by deal source", xlabel="$K")

openx = deals[~deals.stage.isin(["Closed Won", "Closed Lost"])].groupby("forecast_category").amount.sum()
openx = openx.reindex([c for c in ["COMMIT", "BEST_CASE", "PIPELINE"] if c in openx.index])
ax[1, 1].bar([c.replace("_", " ").title() for c in openx.index], openx.values / 1000, color=[TEAL, BLUE, GREY][: len(openx)])
ax[1, 1].set(title=f"Open pipeline by forecast category  (weighted ${kpi['weighted_forecast']/1000:,.0f}K)", ylabel="$K")

t = tickets.groupby("owner").days_to_close.mean().sort_values()
ax[1, 2].barh(t.index, t.values, color=GREY)
ax[1, 2].set(title="Avg days to close support ticket", xlabel="days")

fig.tight_layout(rect=[0, 0, 1, 0.95])
fig.savefig(CHARTS / "dashboard_overview.png", dpi=130)

# ---------- page 2: forecast and product heatmaps ----------
AS_OF = pd.Timestamp("2026-10-31")
won["m"] = pd.to_datetime(won.close_date).dt.to_period("M")
actual = won.groupby("m").amount.sum()
actual = actual.reindex(pd.period_range("2026-01", pd.Period(AS_OF, "M"), freq="M"), fill_value=0)
months_ahead = pd.period_range(pd.Period(AS_OF, "M") + 1, periods=2, freq="M")
open_ = deals[~deals.stage.isin(["Closed Won", "Closed Lost"]) & (deals.pipeline != "Free samples")].copy()
open_["m"] = pd.to_datetime(open_.close_date).dt.to_period("M").clip(lower=months_ahead[0])   # overdue deals roll into next month
open_ = open_[open_.m <= months_ahead[-1]]
w_by_cat = open_.pivot_table(index="m", columns="forecast_category", values="weighted_amount", aggfunc="sum", fill_value=0).reindex(months_ahead, fill_value=0)
run_rate = actual.tail(3).mean()
base = (w_by_cat.sum(axis=1) + run_rate * .8).rename("base")                    # weighted pipeline plus 80% of the recent run rate for deals not yet created
low = base * .65                                                                # cautious: best-case and pipeline deals slip
high = base * 1.35                                                              # upside: best-case deals close faster
fc = pd.DataFrame({"low": low, "base": base, "high": high}).round(0)
fc.to_csv(DATA / "forecast_range.csv")
cum_actual = actual.cumsum()
won_h = won[won["product"] != ""]
heat_region = won_h.pivot_table(index="product", columns="region", values="amount", aggfunc="sum", fill_value=0)
heat_qtr = won_h.pivot_table(index="product", columns="close_quarter", values="amount", aggfunc="sum", fill_value=0)
heat_rep = won_h.pivot_table(index="product", columns="owner", values="amount", aggfunc="sum", fill_value=0)
heat_region.to_csv(DATA / "product_by_region.csv"); heat_qtr.to_csv(DATA / "product_by_quarter.csv"); heat_rep.to_csv(DATA / "product_by_rep.csv")

fig2, a = plt.subplots(2, 3, figsize=(16, 8.8))
fig2.suptitle("RB Tech | Forecast and product performance (synthetic data)", fontsize=14, weight="bold")
am = [m.strftime("%b") for m in actual.index]
fm = [m.strftime("%b") for m in months_ahead]
a[0, 0].bar(am, actual.values / 1000, color=BLUE, label="Actual (closed-won)")
a[0, 0].tick_params(axis="x", labelsize=8)
a[0, 0].set(title="Revenue closed so far, by month", ylabel="$K")
a[0, 0].legend(fontsize=8)
tot_closed = actual.sum() / 1000
wc = open_.groupby("forecast_category").weighted_amount.sum() / 1000
ye = {"Closed so far": tot_closed, "+ Commit": tot_closed + wc.get("COMMIT", 0), "+ Best case": tot_closed + wc.get("COMMIT", 0) + wc.get("BEST_CASE", 0),
      "+ Pipeline": tot_closed + wc.sum()}
a[0, 1].bar(list(ye), list(ye.values()), color=[BLUE, TEAL, GOLD, GREY])
for i_, v_ in enumerate(ye.values()):
    a[0, 1].text(i_, v_ + 1.5, f"${v_:,.0f}K", ha="center", weight="bold")
a[0, 1].set(title="Where the year may end: commit, best case, pipeline", ylabel="$K")
a[0, 1].text(.5, -.2, "Commit = closed so far + commit-stage deals; best case adds best-case deals; pipeline adds early-stage deals (all weighted by stage probability)", transform=a[0, 1].transAxes, ha="center", fontsize=7.5, color="#444")
bot = np.zeros(len(w_by_cat))
for col_, c_ in [("COMMIT", TEAL), ("BEST_CASE", GOLD), ("PIPELINE", GREY)]:
    if col_ in w_by_cat:
        a[0, 2].bar([str(m)[-5:] for m in w_by_cat.index], w_by_cat[col_] / 1000, bottom=bot, color=c_, label=col_.replace("_", " ").title())
        bot += w_by_cat[col_].values / 1000
a[0, 2].legend(fontsize=7)
a[0, 2].set(title="Weighted open pipeline by forecast category", ylabel="$K")
def heat(ax, df, title):
    im = ax.imshow(df.values / 1000, cmap="Blues", aspect="auto")
    ax.set_xticks(range(df.shape[1]), [c.replace("United States", "US") for c in df.columns], rotation=30, ha="right", fontsize=8)
    ax.set_yticks(range(df.shape[0]), [i.replace(" 1x10^6", "") for i in df.index], fontsize=8)
    for i in range(df.shape[0]):
        for j in range(df.shape[1]):
            v = df.values[i, j] / 1000
            ax.text(j, i, f"{v:.1f}", ha="center", va="center", fontsize=7, color="white" if v > df.values.max() / 1000 * .55 else "black")
    ax.set_title(title)
heat(a[1, 0], heat_region, "Product by region, closed-won ($K)")
heat(a[1, 1], heat_qtr, "Product by quarter, closed-won ($K)")
heat(a[1, 2], heat_rep, "Product by rep, closed-won ($K)")
fig2.tight_layout(rect=[0, 0, 1, .95])
fig2.savefig(CHARTS / "dashboard_forecast_and_products.png", dpi=130)
print("forecast", fc.to_dict("list"))
# ---------- page 3: how long deals have been open, by product ----------
RED = "#D1495B"
oa = deals[~deals.stage.isin(["Closed Won", "Closed Lost"]) & (deals.pipeline != "Free samples")].copy()
oa["days_open"] = (AS_OF - pd.to_datetime(oa.create_date)).dt.days
oa["product_name"] = oa["product"].replace("", "(product missing)")
bins_ = [-1, 30, 60, 90, 180, 10000]
lab_ = ["0 to 30", "31 to 60", "61 to 90", "91 to 180", "Over 180"]
oa["age_band"] = pd.cut(oa.days_open, bins_, labels=lab_)
age = oa.age_band.value_counts().reindex(lab_).fillna(0).astype(int)
prod_age = oa.groupby("product_name").agg(open_deals=("deal_id", "count"), avg_days_open=("days_open", "mean")).round(0).sort_values("avg_days_open")
age.to_csv(DATA / "open_deals_by_age_band.csv", header=["open_deals"])
prod_age.to_csv(DATA / "open_deals_age_by_product.csv")
oa[["deal_id", "product_name", "owner", "stage", "days_open"]].sort_values("days_open", ascending=False).to_csv(DATA / "open_deals_age.csv", index=False)
fig3, b3 = plt.subplots(1, 2, figsize=(15, 5.2))
fig3.suptitle("RB Tech | How long deals have been open, and for which product (synthetic data)", fontsize=13, weight="bold")
b3[0].bar(age.index, age.values, color=[TEAL, TEAL, GOLD, RED, RED])
for i_, v_ in enumerate(age.values):
    b3[0].text(i_, v_ + .2, str(v_), ha="center", weight="bold")
b3[0].set(title=f"Open deals by days open ({len(oa)} open deals; red = review list)", xlabel="days since the deal was created", ylabel="deals")
b3[1].barh([p_.replace(" 1x10^6", "") for p_ in prod_age.index], prod_age.avg_days_open, color=BLUE)
for i_, (v_, n_) in enumerate(zip(prod_age.avg_days_open, prod_age.open_deals)):
    b3[1].text(v_ + 2, i_, f"{v_:.0f} days ({n_} deal{'' if n_ == 1 else 's'})", va="center", fontsize=8)
b3[1].set(title="Average days open by product", xlabel="days")
b3[1].set_xlim(0, max(prod_age.avg_days_open) * 1.3)
fig3.tight_layout(rect=[0, 0, 1, .93])
fig3.savefig(CHARTS / "dashboard_open_deal_age.png", dpi=130)
print("done page 3")
print("done")
