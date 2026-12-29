"""Writes the HTML charts of the project pages to includes/. Run: python3 charts/build.py

The figures come from re-runs of the project notebooks. partners.csv holds the
adjusted cost ratio of each repair partner and the ratio built into the simulation.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def pct(x, digits=1):
    return f"{x:.{digits}f}%"


def usd(x):
    return "$" + f"{x:,}".replace(",", "'")


def track(inner):
    return f'<span class="t">{inner}</span>'


def row(label, inner, value, cls=""):
    return (f'<div class="r {cls}"><span>{label}</span> {track(inner)} '
            f'<span class="v">{value}</span></div>')


def bar(x, top):
    return f'<span class="b" style="width:{100 * x / top:.1f}%"></span>'


def dot(x, top, cls="d"):
    return f'<span class="{cls}" style="left:{100 * x / top:.1f}%"></span>'


def interval(lo, hi, top):
    return f'<span class="c" style="left:{100 * lo / top:.1f}%;width:{100 * (hi - lo) / top:.1f}%"></span>'


def key(*items):
    return '<p class="key">' + " ".join(f'<span class="{c}">{t}</span>' for c, t in items) + "</p>"


def chart(name, title, sub, body, foot, cls=""):
    (ROOT / "includes" / f"chart-{name}.html").write_text(
        f'<figure class="chart {cls}"><h3>{title}</h3><p class="sub">{sub}</p>'
        f'{body}<p class="foot">{foot}</p></figure>\n', encoding="utf-8")


# Causal inference -----------------------------------------------------------
fifths = [("Lowest income", 8.5), ("Second", 16.2), ("Middle", 24.9), ("Fourth", 34.6), ("Highest income", 46.5)]
chart("401k-who", "Higher earners join far more often",
      "Share of households with a 401(k) plan, by income fifth",
      "".join(row(n, bar(v, 50), pct(v)) for n, v in fifths),
      "Median income runs from $12'240 in the lowest fifth to $69'612 in the highest.")

steps = [("No controls", 27372, 24075, 30668), ("+ demographics", 22831, 19619, 26043),
         ("+ income", 11965, 8046, 15884), ("+ two earners", 12737, 8942, 16533), ("+ IRA", 11068, 7355, 14782)]
chart("401k-steps", "Income explains most of the gap",
      "Estimated effect on net financial assets as controls are added to a regression",
      "".join(row(n, interval(lo, hi, 32000) + " " + dot(e, 32000), usd(e), "bad" if i == 0 else "")
              for i, (n, e, lo, hi) in enumerate(steps)),
      "Each row adds to the one above. Lines are 95% intervals. Demographics are age, education, family size and marital status. "
      "IRA is an individual retirement account.")

balance = [("Income", .662, .022), ("Has an IRA", .362, .006), ("Two earners", .339, .081), ("Education", .299, .049),
           ("Married", .242, .042), ("Age", .060, .005), ("Family size", .045, .013)]
chart("401k-balance", "After matching, the two groups look alike",
      "Difference between households with and without a plan, in standard deviations",
      key(("k-ring", "Before matching"), ("k-dot", "After matching"))
      + "".join(row(n, '<span class="limit" style="left:14.3%"></span> ' + dot(b, .7, "d ring") + " " + dot(a, .7),
                    f"{b:.2f} to {a:.2f}", "wide") for n, b, a in balance),
      "The dashed line marks 0.1, a common limit for good balance. IRA is an individual retirement account. Matching can only balance what was measured.", "w")

# Claims networks ------------------------------------------------------------
mix = [("Glass", 36.0, 17.3, 512), ("Body", 41.3, 40.0, 3766), ("Engine", 16.9, 24.9, 5148), ("Total loss", 5.8, 17.8, 22865)]
chart("steering-mix", "Steered claims are the cheaper kind",
      "Share of each claim type among steered and other claims",
      key(("k-bar", "Steered"), ("k-bar k-grey", "Not steered"))
      + "".join(row(n, bar(s, 45), pct(s), "pair") + row('<span class="vh">Not steered</span>', bar(o, 45), pct(o), "grey") for n, s, o, _ in mix),
      "Average cost per claim: glass CHF 512, body CHF 3'766, engine CHF 5'148, total loss CHF 22'865. Synthetic data.")

with open(ROOT / "charts" / "partners.csv", encoding="utf-8") as f:
    partners = [(float(r["truth"]), float(r["oe_ratio"])) for r in csv.DictReader(f)]
LO, HI, X0, Y0, W, H = .5, 1.5, 52, 12, 356, 300


def px(v):
    return X0 + W * (v - LO) / (HI - LO)


def py(v):
    return Y0 + H * (HI - v) / (HI - LO)


assert all(LO < v < HI for p in partners for v in p)
ticks = [.5, .75, 1, 1.25, 1.5]
svg = (f'<svg viewBox="0 0 420 362" role="img" aria-label="Scatter plot of {len(partners)} partners. '
       'The adjusted cost ratio follows the true ratio almost exactly.">'
       + "".join(f'<line class="grid" x1="{X0}" x2="{X0 + W}" y1="{py(t):.1f}" y2="{py(t):.1f}"/>'
                 f'<text x="{X0 - 8}" y="{py(t) + 5:.1f}" text-anchor="end">{t:g}</text>'
                 f'<text x="{px(t):.1f}" y="{Y0 + H + 20}" text-anchor="middle">{t:g}</text>' for t in ticks)
       + f'<line class="diag" x1="{px(LO)}" y1="{py(LO)}" x2="{px(HI)}" y2="{py(HI)}"/>'
       + "".join(f'<circle cx="{px(x):.1f}" cy="{py(y):.1f}" r="5"><title>True {x:.2f}, estimated {y:.2f}</title></circle>' for x, y in partners)
       + f'<text x="{X0 + W / 2}" y="{Y0 + H + 44}" text-anchor="middle">True cost ratio in the simulation</text></svg>')
chart("steering-partners", "Adjusted ratios recover the true partner cost",
      "Observed cost divided by expected cost for the same claim mix, one dot per partner",
      svg, f"{len(partners)} partners that received steered claims. 1 means average for the partner type, and the dashed line marks a "
      "perfect estimate. Correlation with the true ratio is 0.996, against 0.11 for raw average cost.")

# Claims process -------------------------------------------------------------
deciles = [(15.16, 15.34), (7.68, 7.43), (6.00, 6.05), (4.99, 5.11), (4.58, 4.35), (3.80, 3.70), (2.94, 3.11), (2.33, 2.51), (1.87, 1.82), (.90, 1.01)]
names = ["Highest risk", "2", "3", "4", "5", "6", "7", "8", "9", "Lowest risk"]
chart("claims-deciles", "Predicted and actual claim rates agree in every group",
      "135'603 test policies in ten equal groups, sorted by predicted risk",
      key(("k-dot", "Actual claim rate"), ("k-ring", "Predicted after calibration"))
      + "".join(row(n, dot(o, 16.5) + " " + dot(p, 16.5, "d ring"), pct(o)) for n, (o, p) in zip(names, deciles)),
      "Values show the actual rate. The average is 5.0%, so the highest group claims three times as often.")

cost = [("Constant median", 1281, "grey"), ("CatBoost (log)", 1339, ""), ("Gamma GLM", 1910, ""), ("CatBoost", 1958, "")]
chart("claims-severity", "No cost model beats a constant guess",
      "Mean absolute error of the predicted cost per claim, lower is better",
      "".join(row(n, bar(v, 2100), "€" + usd(v)[1:], c) for n, v, c in cost),
      "4'989 test claims. (log) means trained on the logarithm of cost. The two best rows predict the typical claim and miss the large ones: "
      "they add up to only 59% and 49% of the total cost.")

# Churn ----------------------------------------------------------------------
tenure = [("0 to 1 months", 72.9, 39.4), ("2 to 6", 23.5, 3.5), ("7 to 12", 10.1, 4.2), ("13 to 18", 12.3, 3.9), ("19 and more", 7.2, 2.5)]
chart("churn-tenure", "New customers with a complaint leave most",
      "Share of customers who left, by months since joining",
      key(("k-bar", "Complained last month"), ("k-bar k-grey", "No complaint"))
      + "".join(row(n, bar(c, 80), pct(c), "pair") + row('<span class="vh">No complaint</span>', bar(o, 80), pct(o), "grey") for n, c, o in tenure),
      "Observed rates, before any model. 5'366 customers with known tenure, at least 213 in each group.")

models = [("CatBoost", .983), ("XGBoost", .982), ("Random forest", .973), ("Logistic", .679)]
chart("churn-models", "Tree models clearly beat logistic regression",
      "PR-AUC on 1'126 test customers, higher is better",
      "".join(row(n, '<span class="limit" style="left:16.9%"></span> ' + bar(v, 1), f"{v:.3f}") for n, v in models),
      "PR-AUC summarises precision and recall for the customers who left. The dashed line marks 0.169, the score of random guessing.")

# Public transport (data engineering). Figures: measured runs of the pipeline, see the page for dates.
match = [("All 9 digits", 19.0, "grey"), ("First 7 digits", 99.3, "")]
chart("transport-match", "Shorter stop numbers made the join work",
      "Share of stop events that found their stop in the official register",
      "".join(row(n, bar(v, 100), pct(v, 0) if v < 90 else pct(v), c) for n, v, c in match),
      "2.6 million stop events of 30 November 2026.")

growth = [("10 December", 50.0), ("11 December", 74.6), ("12 December", 100.3), ("13 December", 119.2), ("16 December", 126.0)]
chart("transport-growth", "The history was loaded in four daily batches",
      "Stop events in production, in millions",
      "".join(row(n, bar(v, 135), f"{v:.1f}") for n, v in growth),
      "Batches keep each run within the daily quota of the free workspace. Since then, one new day arrives per run. All dates are in 2026.")

# Query result from the metric view, 24 October to late December 2026.
with open(ROOT / "charts" / "punctuality.csv", encoding="utf-8") as f:
    hours = [(r["transport_category"], int(r["hour_local"]), int(r["measured_arrivals"]), float(r["on_time_rate"]))
             for r in csv.DictReader(f)]


def rate(rows):
    rows = list(rows)
    return 100 * sum(n * r for _, _, n, r in rows) / sum(n for _, _, n, _ in rows)


modes = sorted(((rate(h for h in hours if h[0] == m), m) for m in {h[0] for h in hours} if m != "Other"), reverse=True)
chart("transport-modes", "S-Bahn trains are most punctual, buses least",
      "Share of arrivals less than 3 minutes late",
      "".join(row({"Long-distance rail": "Long-distance"}.get(m, m), bar(v, 100), pct(v)) for v, m in modes),
      "144 million measured arrivals, 24 October to late December 2026. Buses account for 83% of them.")

HX0, HY0, HW, HH, YLO, YHI = 44, 12, 364, 250, 60, 100


def hx(h):
    return HX0 + HW * (h - 5) / 18


def hy(v):
    return HY0 + HH * (YHI - v) / (YHI - YLO)


lines, dips = "", []
for mode, cls in [("S-Bahn", "l1"), ("Tram", "l2"), ("Bus", "l3")]:
    pts = [(h, 100 * r) for m, h, _, r in hours if m == mode and h >= 5]
    assert len(pts) == 19 and all(YLO < v < YHI for _, v in pts)
    dip = dict(pts)[17]
    dips.append(f"{mode} {dip:.0f}%")
    lines += (f'<polyline class="{cls}" points="' + " ".join(f"{hx(h):.1f},{hy(v):.1f}" for h, v in pts) + '"/>'
              + "".join(f'<circle class="{cls}" cx="{hx(h):.1f}" cy="{hy(v):.1f}" r="{5 if h == 17 else 3}"><title>{mode}, {h}:00 to {h}:59, {v:.1f}%</title></circle>' for h, v in pts)
              + f'<text class="val" x="{hx(17):.1f}" y="{hy(dip) + (-22 if mode == "Tram" else 20):.1f}" text-anchor="middle">{dip:.0f}%</text>')
svg = ('<svg viewBox="0 0 420 312" role="img" aria-label="Line chart of the on-time rate by hour. '
       f'All three lines drop between 5 and 6 pm: {", ".join(dips)}.">'
       + "".join(f'<line class="grid" x1="{HX0}" x2="{HX0 + HW}" y1="{hy(v):.1f}" y2="{hy(v):.1f}"/>'
                 f'<text x="{HX0 - 8}" y="{hy(v) + 5:.1f}" text-anchor="end">{v}%</text>' for v in range(60, 101, 10))
       + "".join(f'<text x="{hx(h):.1f}" y="{HY0 + HH + 22}" text-anchor="middle">{h}</text>' for h in (5, 8, 11, 14, 17, 20, 23))
       + f'<text x="{HX0 + HW / 2}" y="{HY0 + HH + 44}" text-anchor="middle">Hour of the day</text>' + lines + "</svg>")
chart("transport-hours", "Punctuality collapses in the evening rush hour",
      "Share of arrivals less than 3 minutes late, by planned hour",
      key(("k-dot k1", "S-Bahn"), ("k-dot k2", "Tram"), ("k-dot k3", "Bus")) + svg,
      f"Between 5 and 6 pm: {', '.join(dips)}. The scale starts at 60%. Same data as above.")

# Pipeline diagram: a wide drawing for desktop and a tall one for phones ----------------
# Same grammar as the architecture overview of the project: tags, zones, labelled arrows.
SOURCE = ("Source", "Open data", ["Planned and actual", "times, stop register"], "ext")
STEPS = [
    ("1 \u00b7 Daily job", "Landing", ["Downloads only the", "day files still missing"], ""),
    ("2 \u00b7 Auto Loader", "Bronze", ["Keeps every raw row", "with its source file"], ""),
    ("3 \u00b7 Lakeflow", "Silver", ["Sets types, calculates", "delays, keeps history"], ""),
    ("4 \u00b7 Star schema", "Gold", ["Joins each event to the", "stop valid on that day"], "focal"),
    ("5 \u00b7 Checks", "Quality gate", ["At most 0.1% bad rows,", "yesterday is included"], ""),
    ("6 \u00b7 Metric view", "Metrics", ["Defines \u201con time\u201d", "once for everyone"], ""),
]
QUARANTINE = ("", "Quarantine", ["Rows without a day,", "trip or stop"], "side")
FAILED = ("", "Check failed", ["Metrics and dashboard", "are not updated"], "side")


def node(x, y, w, h, tag, name, text, cls):
    out, top = f'<rect class="box" x="{x}" y="{y}" width="{w}" height="{h}" rx="8"/>', y + 26
    if tag:
        out += (f'<rect class="tag" x="{x + 12}" y="{y + 11}" width="{len(tag) * 6.1 + 12:.0f}" height="17" rx="3"/>'
                f'<text class="mono" x="{x + 18}" y="{y + 23}">{tag.upper()}</text>')
        top = y + 50
    out += f'<text class="nm" x="{x + 13}" y="{top}">{name}</text>'
    out += "".join(f'<text x="{x + 13}" y="{top + 20 + 17 * i}">{line}</text>' for i, line in enumerate(text))
    return f'<g class="{cls}">{out}</g>'


def arrow(d, cls="", mark="m"):
    return f'<path class="ar {cls}" d="{d}" marker-end="url(#{mark}{"-" + cls if cls else ""})"/>'


def label(x, y, text, anchor="middle"):
    return f'<text class="mono" x="{x}" y="{y}" text-anchor="{anchor}">{text.upper()}</text>'


def zone(x, y, w, h, text):
    return (f'<rect class="zone" x="{x}" y="{y}" width="{w}" height="{h}" rx="10"/>'
            + label(x + 16, y + 22, text, "start"))


def markers(name):
    return "".join(
        f'<marker id="{name}{"-" + c if c else ""}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
        f'orient="auto"><path class="mk {c}" d="M0 0 10 5 0 10z"/></marker>' for c in ("", "fail", "ext"))


def wide():
    w, h, r1, r2, cols = 176, 100, 140, 300, (222, 442, 662)
    out = markers("m") + zone(202, 1, 656, 535, "Databricks") + zone(894, 208, 161, 273, "For users")
    out += node(1, r1, 156, h, *SOURCE) + arrow(f"M161 {r1 + 50}H217", "ext") + label(180, r1 + 40, "Files")
    out += node(1, r2, 156, h, "CI/CD", "GitHub Actions", ["Tests and deploys", "every change"], "ext")
    out += arrow(f"M161 {r2 + 50}H198", "ext") + label(179, r2 + 40, "Deploy")
    for i, s in enumerate(STEPS):
        x, y = cols[i % 3], r1 if i < 3 else r2
        out += node(x, y, w, h, *s)
        if i % 3:
            out += arrow(f"M{x - 40} {y + 50}H{x - 5}")
    mid, a, b = (r1 + h + r2) / 2, cols[2] + w / 2, cols[0] + w / 2
    out += arrow(f"M{a} {r1 + h + 4}V{mid - 8}q0 8 -8 8H{b + 8}q-8 0 -8 8V{r2 - 5}")
    out += label((a + b) / 2, mid - 8, "Only valid rows")
    out += label(640, r2 + 40, "Passed")
    out += node(cols[2], 20, w, 76, *QUARANTINE) + arrow(f"M{a} {r1 - 4}V101", "fail")
    out += label(a - 10, 122, "Bad rows", "end")
    g = cols[1] + w / 2
    out += node(cols[1], r2 + h + 42, w, 76, *FAILED) + arrow(f"M{g} {r2 + h + 4}V{r2 + h + 37}", "fail")
    out += label(g + 10, r2 + h + 25, "Failed", "start")
    for i, (name, text) in enumerate((("Dashboard", "Daily overview"), ("SQL", "Own queries"), ("Genie", "Plain language"))):
        out += node(908, 246 + 78 * i, 133, 64, "", name, [text], "")
    out += arrow(f"M842 {r2 + 50}H889", "ext")
    return f'<svg class="wide" viewBox="0 0 1056 537" aria-hidden="true">{out}</svg>'


def tall():
    x, w, h, out = 13, 274, 100, ""
    out += node(1, 1, 298, h, *SOURCE) + arrow("M40 105V161", "ext", "n") + label(50, 124, "Files", "start")
    top, y = 128, 166
    for i, s in enumerate(STEPS):
        out += node(x, y, w, h, *s)
        y += h
        if i in (2, 4):
            out += arrow(f"M76 {y + 4}V{y + 52}q0 8 8 8H95", "fail", "n")
            out += node(100, y + 22, w - 87, 76, *(QUARANTINE if i == 2 else FAILED))
            out += arrow(f"M40 {y + 4}V{y + 115}", "", "n")
            y += 120
        elif i < 5:
            out += arrow(f"M40 {y + 4}V{y + 23}", "", "n")
            y += 28
    out = markers("n") + zone(1, top, 298, y + 14 - top, "") + label(287, top + 22, "Databricks", "end") + out
    out += arrow(f"M40 {y + 4}V{y + 41}", "ext", "n")
    out += node(1, y + 46, 298, 82, "", "For users", ["Dashboard, SQL, and Genie for", "questions in plain language"], "")
    out += node(1, y + 142, 298, 82, "", "GitHub Actions", ["Tests and deploys every change", "to the pipeline"], "ext")
    return f'<svg class="tall" viewBox="0 0 300 {y + 225}" aria-hidden="true">{out}</svg>'


(ROOT / "includes" / "diagram-transport.html").write_text(
    '<figure class="chart diagram"><h3>From daily files to one trusted metric</h3>'
    '<p class="sub">Dashed red arrows show what happens to bad rows and failed checks</p>'
    + wide() + tall() + "</figure>\n", encoding="utf-8")

# Data tiers: real text in columns, so it stacks on phones and stays readable for crawlers ----
TIERS = [  # name, tool, format, example, label of the arc to the next tier
    ("Landing", "Download task", "CSV files", "Day files and the official stop register", "Auto Loader"),
    ("Bronze", "Auto Loader", "Delta, streaming", "Every raw row with its file path, nothing dropped", "Check + type"),
    ("Silver", "Expectations and Auto CDC", "Delta, with history", "Typed stop events, rejected rows in quarantine", "Star schema"),
    ("Gold", "Materialized views", "Star schema with keys", "Each event with the stop as it was that day", "Measures"),
    ("Metrics", "Metric view in YAML", "Unity Catalog metric view", "On-time rate, with English and German synonyms", ""),
]
tiers = "".join(
    f'<li{" class=focal" if name == "Gold" else ""}>' + (f'<i class="arc" aria-hidden="true"><span>{arc}</span></i>' if arc else "")
    + f"<h4>{name}</h4><dl><dt>Tool</dt><dd>{tool}</dd><dt>Format</dt><dd>{fmt}</dd><dt>Holds</dt><dd>{holds}</dd></dl></li>"
    for name, tool, fmt, holds, arc in TIERS)
(ROOT / "includes" / "diagram-tiers.html").write_text(
    '<figure class="chart diagram"><h3>What each data tier adds</h3>'
    '<p class="sub">Raw files and rows are kept, so an error can be traced back to its source</p>'
    f'<ol class="tiers">{tiers}</ol></figure>\n', encoding="utf-8")

# Approach diagrams of the data science projects: stages from left to right, stacked on phones ----
def approach(name, title, sub, stages):
    """stages: list of stages, each a list of (tag, heading, text, class) boxes that run side by side."""
    items = "".join(
        "<li>" + "".join(f'<div class="step {cls}"><span class="tag">{tag}</span><h4>{head}</h4><p>{text}</p></div>'
                         for tag, head, text, cls in stage) + "</li>" for stage in stages)
    (ROOT / "includes" / f"diagram-{name}.html").write_text(
        f'<figure class="chart diagram"><h3>{title}</h3><p class="sub">{sub}</p>'
        f'<ol class="stages">{items}</ol></figure>\n', encoding="utf-8")


approach("401k", "Three routes to one question",
         "Each route rests on different assumptions, so agreement between them adds confidence", [
             [("Data", "9'915 households", "Plan, savings, income and family", "")],
             [("Baseline", "Raw comparison", "Mixes the plan with income", "raw")],
             [("Route 1", "Compare like with like", "Regression, matching, weighting", ""),
              ("Route 2", "Model both sides", "Doubly robust, Double ML", "focal"),
              ("Route 3", "Use an instrument", "Does the employer offer a plan?", "")],
             [("Stress test", "Look for weak spots", "Could a hidden factor explain the effect?", "")]])
approach("networks", "Methods tested against a known truth",
         "The simulation knows the real effects, so every estimate can be checked", [
             [("Simulation", "10'000 claims", "60 partners with built-in effects", "")],
             [("Partners", "Expected cost", "Gamma regression for the claim mix", ""),
              ("Steering", "Who is steered?", "Model of steering and model of cost", "")],
             [("Partners", "Adjusted ratio", "Partial pooling for small partners", ""),
              ("Steering", "Adjusted effect", "Doubly robust, causal forest", "")],
             [("Check", "Compare with the truth", "Do the estimates match the built-in effects?", "focal")]])
approach("claims", "How a score becomes a probability",
         "Calibration and testing use policies that the model was not trained on", [
             [("Data", "678'013 policies", "About 5% have a claim", "")],
             [("Rank", "Three models", "Logistic regression, random forest, CatBoost", "")],
             [("Calibrate", "Four methods", "Turn scores into claim rates on a held-out split", "focal")],
             [("Test", "135'603 policies", "Do predicted and actual rates agree?", "")]])
approach("churn", "Three data splits, one fair comparison",
         "All four models use the same split. Repeated records weaken the separation, see Limits", [
             [("Data", "5'630 customers", "16.8% of them left", "")],
             [("70%: train", "Four models", "One shared pipeline, tuned with cross-validation", "")],
             [("10%: calibrate", "Adjust the scores", "Beta or sigmoid calibration", "")],
             [("20%: test", "Score and explain", "PR-AUC, threshold and SHAP values", "focal")]])


# Mini charts for the home page cards ---------------------------------------------------------
def mini(name, rows, top, caption=""):
    body = "".join(f'<div class="{cls}"><span>{label}</span><u style="width:{max(100 * v / top, .8):.1f}%"></u><em>{text}</em></div>'
                   for label, v, text, cls in rows)
    (ROOT / "includes" / f"chart-mini-{name}.html").write_text((f'<p class="l mini">{caption}</p>' if caption else "") + f'<div class="bars mini">{body}</div>\n', encoding="utf-8")


mini("401k", [("Raw gap", 27372, usd(27372), "x"), ("Adjusted", 11238, usd(11238), "")], 27372)
mini("steering", [("Raw saving", 44.2, "44.2%", "x"), ("Adjusted", 6.0, "6.0%", "")], 44.2)
mini("claims", [("Before", 38.4, "38 points", "x"), ("Calibrated", .05, "0.05 points", "")], 38.4)
mini("churn", [("Complained", 72.9, "72.9%", ""), ("No complaint", 39.4, "39.4%", "g")], 72.9,
     "Share of new customers who left")

shown = {t: rate(h for h in hours if h[1] == t) for t in range(5, 24)}
low = min(shown, key=shown.get)
(ROOT / "includes" / "chart-mini-hours.html").write_text(
    '<div class="mini"><p class="l">Share of arrivals on time, by hour of the day</p>'
    '<div class="hours" role="img" aria-label="' + f"Lowest at {low}:00 with {shown[low]:.0f}%, highest at {max(shown, key=shown.get)}:00 with {max(shown.values()):.0f}%" + '">'
    + "".join(f'<i class="{"low" if h == low else ""}" style="height:{v:.0f}%"><b>{f"{v:.0f}%" if h in (5, low, 23) else ""}</b><small>{h}</small></i>'
              for h, v in shown.items()) + "</div></div>\n", encoding="utf-8")

# Mark the files as raw HTML, otherwise Quarto turns the ' in 12'283 into a curly quote ----
for path in [*(ROOT / "includes").glob("chart-*.html"), *(ROOT / "includes").glob("diagram-*.html")]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("```"):
        path.write_text("```{=html}\n" + text.strip() + "\n```\n", encoding="utf-8")
