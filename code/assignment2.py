"""ECO346 Assignment 2 (Fall 2026, Section B) - FA24-BED-058.

Focus country: Ecuador. Comparison: Israel, Algeria, Zimbabwe, Finland, Pakistan.
Run from the repository root:  python code/assignment2.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")                      # save files without opening windows
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy.cluster.hierarchy import leaves_list, linkage
from scipy.spatial.distance import squareform
from statsmodels.tsa.filters.hp_filter import hpfilter

# ---------------------------------------------------------------- setup
BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
FIG = Path(__file__).resolve().parent.parent / "figures"
FIG.mkdir(exist_ok=True)

FOCUS = "ECU"
MINE = ["ECU", "ISR", "DZA", "ZWE", "FIN", "PAK"]
NAMES = {"ECU": "Ecuador", "ISR": "Israel", "DZA": "Algeria",
         "ZWE": "Zimbabwe", "FIN": "Finland", "PAK": "Pakistan"}
COL = {"ECU": "#D55E00", "ISR": "#0072B2", "DZA": "#009E73",
       "ZWE": "#CC79A7", "FIN": "#56B4E9", "PAK": "#000000"}
plt.rcParams.update({"font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.titleweight": "bold"})


def save(fig, name):
    fig.savefig(FIG / name, bbox_inches="tight")
    plt.close(fig)


def spread(values, gap):
    """Move label positions apart so that they do not overlap."""
    order = np.argsort(values)
    pos = np.array(values, dtype=float)
    for _ in range(200):
        for a, b in zip(order[:-1], order[1:]):
            d = pos[b] - pos[a]
            if d < gap - 1e-9:
                pos[a] -= (gap - d) / 2
                pos[b] += (gap - d) / 2
    return pos


wdi = pd.read_csv(BASE + "wdi_multi.csv")
countries = pd.read_csv(BASE + "countries.csv")
mpd = pd.read_csv(BASE + "mpd2023.csv")

# ---------------------------------------------------------------- cross-section
IND = ["gdppc_ppp", "life_exp", "u5mr", "ter_gross",
       "internet", "lfp_female", "fertility", "urban"]

recent = wdi[wdi.year.between(2019, 2024)].sort_values(["iso3", "year"])
# groupby().last() takes the last NON-MISSING value of every column separately
cs = recent.groupby("iso3")[IND].last().dropna()
cs = cs[cs.index.isin(countries.iso3)]
print("Cross-section countries:", len(cs))
assert len(cs) == 137

# ---------------------------------------------------------------- Question 1
GOAL = {"gdppc_ppp": (np.log(100), np.log(75000)), "life_exp": (20, 85),
        "u5mr": (200, 0), "ter_gross": (0, 100),
        "internet": (0, 100), "lfp_female": (0, 100)}

score = pd.DataFrame(index=cs.index)
for v, (lo, hi) in GOAL.items():
    x = np.log(cs[v]) if v == "gdppc_ppp" else cs[v]
    # for u5mr lo=200 and hi=0, so the same formula reverses it
    score[v] = ((x - lo) / (hi - lo)).clip(0, 1)

five = ["gdppc_ppp", "life_exp", "u5mr", "ter_gross", "internet"]
index = pd.DataFrame({
    "I1": score[five].mean(axis=1),
    "I2": score[five].prod(axis=1) ** (1 / 5),
    "I3": score[five + ["lfp_female"]].mean(axis=1),
})
rank = index.rank(ascending=False, method="min").astype(int)

print("\nRanks:\n", rank.loc[MINE])
print("\nIndex values:\n", index.loc[MINE].round(4))
move12 = (rank.I2 - rank.I1).abs()
move13 = (rank.I3 - rank.I1).abs()
print("\nMean rank move, my six:  I1->I2 %.2f   I1->I3 %.2f"
      % (move12.loc[MINE].mean(), move13.loc[MINE].mean()))
print("Mean rank move, all 137: I1->I2 %.2f   I1->I3 %.2f"
      % (move12.mean(), move13.mean()))

# slopegraph: one line per country across the three indices
fig, ax = plt.subplots(figsize=(10, 7.5))
cols = ["I1", "I2", "I3"]
# label heights, moved apart where two ranks are very close
pos = {k: dict(zip(MINE, spread(rank.loc[MINE, k].values, 4.5))) for k in cols}
for c in MINE:
    r = rank.loc[c, cols].values
    ax.plot(range(3), r, color=COL[c], lw=3.5 if c == FOCUS else 2,
            marker="o", ms=5)
    ax.text(-0.08, pos["I1"][c], f"{NAMES[c]}  {r[0]}", ha="right",
            va="center", color=COL[c], fontweight="bold")
    ax.text(2.08, pos["I3"][c], f"{r[2]}  {NAMES[c]}", ha="left",
            va="center", color=COL[c], fontweight="bold")
    ax.text(1, r[1] - 1.5, str(r[1]), ha="center", va="bottom",
            color=COL[c], fontsize=9)
ax.set_xticks(range(3), ["I1\narithmetic, 5 scores", "I2\ngeometric, 5 scores",
                         "I3\narithmetic, 6 scores"])
ax.set_xlim(-0.55, 2.55)
ax.set_ylim(137, -4)                        # rank 1 at the top
ax.set_yticks([1, 20, 40, 60, 80, 100, 120, 137])
ax.set_ylabel("World rank out of 137 (1 = highest)")
ax.set_title("Figure 1. World ranks under three composite indices", loc="left")
save(fig, "fig1_ranks.svg")

# ---------------------------------------------------------------- Question 2
LABEL = {"gdppc_ppp": "Log GDP per capita", "life_exp": "Life expectancy",
         "u5mr": "Under-5 mortality", "ter_gross": "Tertiary enrollment",
         "internet": "Internet use", "lfp_female": "Female labour force",
         "fertility": "Fertility", "urban": "Urban share"}
data = cs.copy()
data["gdppc_ppp"] = np.log(data.gdppc_ppp)
corr = data.corr(method="spearman")

# hierarchical clustering: distance 1 - rho puts indicators that move together side by side
dist = squareform((1 - corr).values, checks=False)
new = corr.index[leaves_list(linkage(dist, method="average", optimal_ordering=True))]
mean_abs = (corr.abs().sum() - 1) / (len(IND) - 1)
# the odd one out goes last, so it does not split the two related blocks
odd = mean_abs.idxmin()
new = [v for v in new if v != odd] + [odd]
corr_o = corr.loc[new, new]
print("\nSpearman matrix:\n", corr_o.round(2))
print("\nMean |rho| with the other seven:\n", mean_abs.sort_values().round(3))

fig, ax = plt.subplots(figsize=(8, 6.5))
sns.heatmap(corr_o.rename(index=LABEL, columns=LABEL), cmap="RdBu_r",
            vmin=-1, vmax=1, center=0, annot=True, fmt=".2f", square=True,
            linewidths=0.5, cbar_kws={"label": "Spearman rank correlation"}, ax=ax)
ax.set_title("Figure 2a. How eight indicators move together (137 countries)", loc="left")
save(fig, "fig2a_heatmap.svg")

six = five + ["lfp_female"]
short = ["GDP (log)", "Life exp.", "Child survival", "Tertiary",
         "Internet", "Women in LF"]
fig, axes = plt.subplots(2, 3, figsize=(11, 6.8), sharex=True, sharey=True)
for ax, c in zip(axes.flat, MINE):
    ax.bar(range(6), score.loc[c, six], color=COL[c] if c != "PAK" else "#555555")
    ax.scatter(range(6), score[six].median(), marker="_", s=380, color="red",
               linewidths=2, zorder=3, label="Median of 137 countries")
    for i, v in enumerate(score.loc[c, six]):
        ax.text(i, 1.05, f"{v:.2f}", ha="center", fontsize=8)
    ax.set_title(NAMES[c])
    ax.set_ylim(0, 1.12)
    ax.set_xticks(range(6), short, rotation=45, ha="right")
axes[0, 0].set_ylabel("Goalpost score (0-1)")
axes[1, 0].set_ylabel("Goalpost score (0-1)")
fig.suptitle("Figure 2b. Country profiles on the six goalpost scores "
             "(red line = median of 137)", fontweight="bold")
fig.tight_layout()
save(fig, "fig2b_profiles.svg")
print("\nScores:\n", score.loc[MINE].round(3))
print("Medians:\n", score.median().round(3))

# ---------------------------------------------------------------- panel
p = mpd[mpd.year.between(1950, 2022)]
wide = p.pivot(index="year", columns="countrycode", values="gdppc")
wide = wide.dropna(axis=1)                  # all 73 years present
wide = wide.drop(columns=["RUS", "SUN", "CSK", "YUG"], errors="ignore")
print("\nPanel countries:", wide.shape[1])
assert wide.shape == (73, 141)
years = wide.index.values

# ---------------------------------------------------------------- Question 3
y = wide[FOCUS]
ln = np.log(y)
BASE_YEAR = 2000
growth = 100 * (np.log(y[2022]) - np.log(y[1950])) / 72
ma = ln.rolling(5, center=True).mean()
_, hp = hpfilter(ln, lamb=100)

print("\nBase year:", BASE_YEAR, "  Average growth 1950-2022: %.2f %%" % growth)
print(pd.DataFrame({"gdppc": y, "index": 100 * y / y[BASE_YEAR],
                    "log": ln, "ma5": ma, "hp": hp})
      .loc[[1950, 1972, 1975, 1980, 1998, 1999, 2000, 2014] + list(range(2018, 2023))]
      .round(3))

fig, axes = plt.subplots(2, 2, figsize=(11.5, 7.5), sharex=True)
a, b, c, d = axes.flat
a.plot(years, y, color=COL[FOCUS])
a.set_title("(a) Level, linear axis", loc="left")
a.set_ylabel("GDP per capita (2011 US$, PPP)")
b.plot(years, y, color=COL[FOCUS])
b.set_yscale("log")
ticks = [2000, 3000, 5000, 8000, 12000]
b.set_yticks(ticks, [f"{t:,}" for t in ticks])
b.minorticks_off()
b.set_title("(b) Level, log axis", loc="left")
b.set_ylabel("GDP per capita (log scale)")
c.plot(years, 100 * y / y[BASE_YEAR], color=COL[FOCUS])
c.axhline(100, color="grey", ls=":", lw=1)
c.axvline(BASE_YEAR, color="grey", ls=":", lw=1)
c.set_title(f"(c) Index, {BASE_YEAR} = 100", loc="left")
c.set_ylabel("Index")
d.plot(years, ln, color="#bbbbbb", lw=2.5, label="Log GDP per capita")
d.plot(years, ma, color="#0072B2", label="Centered 5-year moving average")
d.plot(years, hp, color="#D55E00", ls="--", label="HP trend (lambda = 100)")
d.set_title("(d) Log, moving average and HP trend", loc="left")
d.set_ylabel("Natural log")
d.legend(frameon=False, fontsize=8)
fig.suptitle("Figure 3. Ecuador, GDP per capita 1950-2022 (four views)",
             fontweight="bold")
fig.tight_layout()
save(fig, "fig3_ecuador.svg")

# ---------------------------------------------------------------- Question 4a
fig, ax = plt.subplots(figsize=(11, 6.5))
ax.plot(years, wide, color="#cfcfcf", lw=0.6)
for k in MINE:
    ax.plot(years, wide[k], color=COL[k], lw=2)
ax.set_yscale("log")
ticks = [500, 1000, 2000, 5000, 10000, 20000, 50000, 100000]
ax.set_yticks(ticks, [f"{t:,}" for t in ticks])
ax.minorticks_off()
lab_y = spread(np.log10(wide.loc[2022, MINE].values), 0.075)
for k, ly in zip(MINE, lab_y):
    ax.annotate(NAMES[k], xy=(2022, wide.loc[2022, k]), xytext=(2025, 10 ** ly),
                color=COL[k], va="center", fontweight="bold",
                arrowprops=dict(arrowstyle="-", color=COL[k], lw=0.6))
ax.set_xlim(1950, 2034)
ax.set_ylabel("GDP per capita (2011 US$, PPP, log scale)")
ax.set_title("Figure 4a. My six countries among all 141, 1950-2022", loc="left")
save(fig, "fig4a_trajectories.svg")

# ---------------------------------------------------------------- Question 4b
double = {}
for k in MINE:
    hit = wide.index[wide[k] >= 2 * wide.loc[1950, k]]
    double[k] = int(hit[0]) if len(hit) else None
print("\nDoubling years:", double)

fig, ax = plt.subplots(figsize=(10, 6))
ends = {}
for k in MINE:
    t0 = double[k]
    if t0 is None:
        continue
    s = 100 * wide[k] / wide.loc[t0, k]
    s.index = s.index - t0
    s = s.loc[-10:25]
    ax.plot(s.index, s.values, color=COL[k], lw=2)
    ends[k] = (s.index[-1], s.values[-1])
lab_y = spread([v[1] for v in ends.values()], 8)
for (k, (x, v)), ly in zip(ends.items(), lab_y):
    ax.annotate(f"{NAMES[k]} (t=0: {double[k]})", xy=(x, v), xytext=(27, ly),
                color=COL[k], va="center", fontweight="bold",
                arrowprops=dict(arrowstyle="-", color=COL[k], lw=0.6))
ax.axvline(0, color="grey", ls=":")
ax.hlines(100, -10, 25, color="grey", ls=":")
ax.set_xlim(-10, 42)
ax.set_xticks(range(-10, 26, 5))
ax.set_xlabel("Years from the doubling year")
ax.set_ylabel("GDP per capita index (100 at t = 0)")
ax.set_title("Figure 4b. Before and after doubling the 1950 income", loc="left")
never = [NAMES[k] for k in MINE if double[k] is None]
if never:
    ax.text(0.01, 0.97, "Never doubled by 2022: " + ", ".join(never),
            transform=ax.transAxes, va="top")
save(fig, "fig4b_event_time.svg")

# ---------------------------------------------------------------- Question 4c
logw = np.log(wide)
sd_six = logw[MINE].std(axis=1)      # sample standard deviation (n - 1)
sd_all = logw.std(axis=1)
print("\nSD six:  1950 %.2f  2022 %.2f" % (sd_six[1950], sd_six[2022]))
print("SD all:  1950 %.2f  2022 %.2f" % (sd_all[1950], sd_all[2022]))
for yr in [1950, 1960, 1970, 1980, 1990, 2000, 2010, 2020, 2022]:
    print(yr, round(sd_six[yr], 3), round(sd_all[yr], 3))
print("six max", sd_six.idxmax(), round(sd_six.max(), 3), "min", sd_six.idxmin(), round(sd_six.min(), 3))
print("all max", sd_all.idxmax(), round(sd_all.max(), 3))
print(wide.loc[[1950, 2022], MINE].round(0))

fig, ax = plt.subplots(figsize=(10, 5.5))
ax.plot(years, sd_six, color="#D55E00", lw=2.2)
ax.plot(years, sd_all, color="#555555", lw=2.2)
ax.text(2023, sd_six[2022], "My six", color="#D55E00", va="center", fontweight="bold")
ax.text(2023, sd_all[2022], "All 141", color="#555555", va="center", fontweight="bold")
ax.set_xlim(1950, 2031)
ax.set_ylim(0, None)
ax.set_ylabel("Standard deviation of log GDP per capita")
ax.set_title("Figure 4c. Sigma convergence: six countries and the world", loc="left")
save(fig, "fig4c_sigma.svg")