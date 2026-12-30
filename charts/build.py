"""Writes the HTML charts of the project pages to includes/. Run: python3 charts/build.py

The figures come from the result files of the project repositories. partners.csv holds the
adjusted cost ratio of each repair partner and the ratio built into the simulation.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def pct(x, digits=1):
    return f"{x:.{digits}f}%"


def usd(x):
    return ("\u2212" if x < 0 else "") + "$" + f"{abs(x):,}".replace(",", "'")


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


def span(e, lo, hi, a, b):
    """Dot with interval on a scale from a to b, which may start below zero. The dashed line marks zero."""
    at = lambda v: 100 * (v - a) / (b - a)
    zero = f'<span class="limit" style="left:{at(0):.1f}%"></span> ' if a < 0 else ""
    dot_ = "" if e is None else f' <span class="d" style="left:{at(e):.1f}%"></span>'
    return f'{zero}<span class="c" style="left:{at(lo):.1f}%;width:{at(hi) - at(lo):.1f}%"></span>{dot_}'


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

outcomes = [("Money in the plan", 8489, 7993, 8985), ("Other savings", -127, -2320, 2065),
            ("Both together", 8288, 6024, 10552), ("With home equity", 8363, 4727, 11998)]
chart("401k-outcomes", "New wealth, not moved money",
      "Average effect of an offer on what a household owns",
      "".join(row(n, span(e, lo, hi, -4000, 13000), usd(e)) for n, e, lo, hi in outcomes),
      "Lines are 95% intervals, the dashed line marks zero. If households had only moved money into the plan, other savings would have shrunk.")

answers = [("Raw gap", 27372, 24075, 30668, "bad"), ("Adjusted", 15040, 11130, 18950, ""), ("Through the offer", 14787, 10143, 19432, "")]
chart("401k-page", "Two strategies, one answer",
      "Effect of joining a plan on net financial assets, for the households that joined",
      "".join(row(n, interval(lo, hi, 32000) + " " + dot(e, 32000), usd(e), c) for n, e, lo, hi, c in answers),
      "Lines are 95% intervals. \"Adjusted\" assumes no hidden savings motive. \"Through the offer\" allows one, but assumes that an offer "
      "changes wealth only through joining.")

chart("401k-single", "Certain on average, uncertain for one household",
      "Effect of an offer on net financial assets",
      row("Average household", span(8288, 6024, 10552, -65000, 95000), usd(8288))
      + row("One typical household", span(None, -57955, 84882, -65000, 95000), "unknown", "grey"),
      "Top: 95% interval of the average. Bottom: 90% interval for the effect on a single household, typically <span style=\"white-space:nowrap\">\u2212$57'955</span> to $84'882. "
      "The dashed line marks zero.")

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

effects = [("All claims", 5.9, 4.7, 7.2, -.5, 12.4, 5.0), ("Glass", 15.7, 14.7, 16.8, 6.9, 24.6, 15.2), ("Body", 8.5, 7.6, 9.5, 3.1, 14.0, 7.6),
           ("Engine", 5.9, 4.4, 7.3, .2, 11.6, 5.7), ("Total loss", 3.5, .9, 6.1, -11.4, 18.4, 2.1)]
chart("steering", "Clear for these partners, open for a new network",
      "Estimated saving in repair cost, with two 95% intervals",
      key(("k-bar", "These partners"), ("k-bar k-grey", "Any such network"))
      + "".join(row(n, span(e, lo, hi, -14, 26), pct(e), "pair") + row('<span class="vh">Any such network</span>', span(None, a, b, -14, 26), "", "grey")
                for n, e, lo, hi, a, b, _ in effects),
      "Synthetic data. The dashed line marks no saving. The simulation has 5.0% for all claims, 15.2% for glass, 7.6% for body, 5.7% for engine and 2.1% for total loss built in.")

capacity = [("None", 151, 21, 281, 71), ("25% more", 439, 308, 570, 407), ("50% more", 546, 407, 685, 567), ("Twice as many", 667, 519, 815, 785)]
chart("steering-choice", "Good partners need room for more claims",
      "Extra saving per year from choosing the partner by cost, by spare capacity",
      key(("k-dot", "Estimate from later claims"), ("k-ring", "True value in the simulation"))
      + "".join(row(n, interval(lo, hi, 850) + " " + dot(e, 850) + " " + dot(t, 850, "d ring"), f"CHF {e}k") for n, e, lo, hi, t in capacity),
      "Lines are 95% intervals. Partners were rated on claims of 2021 and 2022, the rule was tested on 2023 and 2024. "
      "Region, repair time and satisfaction must not get worse.")

# Claims process -------------------------------------------------------------
chart("claims-block", "Every policy at the start of the file has a claim",
      "Share of policies with a claim",
      row("First 9'387", bar(100, 100), "100%", "bad") + row("&hellip; with an amount", bar(3.1, 100), "3.1%") + row("All others", bar(3.7, 100), "3.7%"),
      "678'013 policies. In the first block, almost no claim has an amount in the cost table. The block was removed.")

deciles = [(2.93, 2.80), (3.83, 3.80), (4.40, 4.45), (4.92, 4.96), (5.47, 5.27), (6.10, 5.93), (6.89, 6.91), (8.09, 8.15), (10.49, 10.43), (20.77, 21.23)][::-1]
names = ["Highest risk", "2", "3", "4", "5", "6", "7", "8", "9", "Lowest risk"]
chart("claims-deciles", "Predicted and actual claims agree in every group",
      "Claims per 100 policy years, ten groups of equal size, sorted by predicted risk",
      key(("k-dot", "Actual"), ("k-ring", "Predicted"))
      + "".join(row(n, dot(o, 23) + " " + dot(p, 23, "d ring"), f"{o:.1f}") for n, (p, o) in zip(names, deciles)),
      "LightGBM, tested on policies that the model has not seen. The average is 7.4 claims per 100 policy years.")

explained = [("Linear GLM", 4.1, 3.9, 4.3), ("Spline GLM", 4.9, 4.6, 5.1), ("Neural network", 5.3, 5.1, 5.6), ("LightGBM", 6.5, 6.2, 6.7)]
chart("claims-models", "Boosting sees more, chance sees most",
      "Share of the differences in claim frequency that a model explains",
      "".join(row(n, interval(lo, hi, 8) + " " + dot(e, 8), pct(e)) for n, e, lo, hi in explained),
      "Share of Poisson deviance with 95% intervals. The rest is mostly chance. The neural network starts from the spline GLM.")

chart("claims-severity", "A few claims carry the cost",
      "Share of all claims and share of the total cost",
      key(("k-bar", "Share of cost"), ("k-bar k-grey", "Share of claims"))
      + "".join(row(n, bar(c, 45), pct(c), "pair") + row('<span class="vh">Share of claims</span>', bar(k, 45), pct(k), "grey")
                for n, c, k in [("Four fixed amounts", 21.1, 40.8), ("Largest 1%", 38.1, 1.0)]),
      "26'137 claims. Four amounts between €1'128 and €1'204 look like flat rates. The most expensive claim alone is 6.9% of the cost.")

# Churn ----------------------------------------------------------------------
tenure = [("0 to 1 months", 69.4, 36.8), ("2 to 6", 20.0, 2.8), ("7 to 12", 9.0, 4.9), ("13 to 18", 14.5, 4.4), ("19 and more", 6.8, 2.0)]
chart("churn-tenure", "New customers with a complaint leave most",
      "Share of customers who left, by months since joining",
      key(("k-bar", "Complained last month"), ("k-bar k-grey", "No complaint"))
      + "".join(row(n, bar(c, 80), pct(c), "pair") + row('<span class="vh">No complaint</span>', bar(o, 80), pct(o), "grey") for n, c, o in tenure),
      "Observed rates, before any model. 2'305 customers with known tenure, at least 100 in each group.")

leak = [("Published data", .971, "bad"), ("Exact copies out", .956, "bad"), ("Split by customer", .921, ""), ("One row each", .918, "")]
chart("churn-leak", "Hidden copies made the model look better",
      "PR-AUC of the same model, validated in four ways",
      "".join(row(n, dot(v - .85, .15), f"{v:.3f}", c) for n, v, c in leak),
      "The scale runs from 0.85 to 1. In the first two rows, copies of test customers are part of the training data.")

models = [("Random forest", .912, .886, .938), ("XGBoost", .900, .870, .931), ("CatBoost", .899, .857, .940), ("TabPFN v2", .892, .862, .921),
          ("Spline logistic", .752, .714, .791), ("Logistic", .691, .655, .727)]
chart("churn-models", "Four models tie, logistic regression falls behind",
      "PR-AUC in repeated cross-validation, higher is better",
      "".join(row(n, '<span class="limit" style="left:16.6%"></span> ' + interval(lo, hi, 1) + " " + dot(v, 1), f"{v:.3f}") for n, v, lo, hi in models),
      "Lines are 95% intervals. The dashed line marks 0.166, the score of random guessing. TabPFN is a pre-trained neural network for small tables.")

uplift = [("Contacted first", 6.5, 3.9), ("Second fifth", 7.6, 5.2), ("Third fifth", 5.7, 4.2), ("Fourth fifth", 1.0, 4.5), ("Contacted last", 1.8, 4.9)]
chart("churn-uplift", "A risk score does not find those who react",
      "Extra visits per 100 customers, caused by an e-mail",
      key(("k-bar", "Ranked by predicted effect"), ("k-bar k-grey", "Ranked by risk"))
      + "".join(row(n, bar(u, 8.5), f"{u:.1f}", "pair") + row('<span class="vh">Ranked by risk</span>', bar(r, 8.5), f"{r:.1f}", "grey") for n, u, r in uplift),
      "Hillstrom data: a randomised test with 42'693 customers of another shop. The average is 4.5 extra visits.")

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


approach("401k", "Two questions, one set of models",
         "Every estimate uses the same models, so differences come from the question", [
             [("Data", "9'915 households", "Offer, plan, savings, income and family", "")],
             [("Question 1", "Effect of the offer", "What a company or a government decides", "focal"),
              ("Question 2", "Effect of joining", "A choice of the household", "")],
             [("Who gains", "Rank and measure", "On separate halves of the data", ""),
              ("One household", "Conformal intervals", "What can be said about a single case?", "")],
             [("Stress test", "Look for weak spots", "How strong must a hidden factor be?", "")]])
approach("networks", "From a fair comparison to a decision",
         "The simulation knows the real effects, so every estimate can be checked", [
             [("Simulation", "10'000 claims", "60 partners with built-in effects", "")],
             [("Partners", "Fair comparison", "Same type of claim, ranks with uncertainty", ""),
              ("Steering", "Adjusted effect", "Doubly robust, two kinds of intervals", "")],
             [("Decision", "Which partner?", "Lowest cost within the capacity limits", "focal")],
             [("Check", "500 networks", "How often do the intervals hold?", "")]])
approach("claims", "From repaired data to a premium",
         "All models are tested on policies that they have not seen", [
             [("Data", "678'013 policies", "Two tables that do not agree", "")],
             [("Repair", "Fix the labels", "Only claims with an amount count", "focal")],
             [("How often", "Claim frequency", "GLM, boosting and a neural network", ""),
              ("How expensive", "Claim cost", "Fixed amounts, ordinary and large claims", "")],
             [("Result", "Pure premium", "Does each group pay for itself?", "")]])
approach("churn", "Three questions, three datasets",
         "One table cannot answer everything, so each question uses data that can", [
             [("Repair", "One row per customer", "Half of the rows are hidden copies", "focal")],
             [("Who", "Who leaves?", "Six models, 25 test folds each", ""),
              ("Whom", "Who reacts?", "A randomised e-mail test", ""),
              ("When", "When is the next order?", "Two years of orders", "")],
             [("Decision", "Whom to contact", "Threshold from cost and benefit", "")]])


# Mini charts for the home page cards ---------------------------------------------------------
def mini(name, rows, top, caption=""):
    body = "".join(f'<div class="{cls}"><span>{label}</span><u style="width:{max(100 * v / top, .8):.1f}%"></u><em>{text}</em></div>'
                   for label, v, text, cls in rows)
    (ROOT / "includes" / f"chart-mini-{name}.html").write_text((f'<p class="l mini">{caption}</p>' if caption else "") + f'<div class="bars mini">{body}</div>\n', encoding="utf-8")


mini("401k", [("Raw gap", 19559, usd(19559), "x"), ("Adjusted", 8288, usd(8288), "")], 19559)
mini("steering", [("Raw saving", 44.2, "44.2%", "x"), ("Adjusted", 5.9, "5.9%", "")], 44.2)
mini("claims", [("Riskiest tenth", 21.2, "21.2", ""), ("Safest tenth", 2.8, "2.8", "g")], 21.2, "Actual claims per 100 policy years, by predicted risk")
mini("churn", [("Hidden copies", .971, "0.971", "x"), ("One row each", .918, "0.918", "")], 1, "Score of the same model (PR-AUC)")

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
