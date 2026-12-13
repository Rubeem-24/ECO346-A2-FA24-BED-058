# ECO346 Assignment 2: Data Visualization Techniques for Economists

**Registration number:** FA24-BED-058 · **Section:** B · **FA24-BED-058**

**Focus country:** Ecuador (ECU)
**Comparison countries:** Israel, Algeria, Zimbabwe, Finland and Pakistan

## Key results

| Item | Value |
|---|---|
| Ecuador world rank: I1 / I2 / I3 (out of 137) | 67 / 62 / 67 |
| Least correlated indicator | Female labour force participation (`lfp_female`) |
| Base year for the index | 2000 |
| Average annual growth, Ecuador, 1950–2022 | 1.70% |
| Doubling year, Ecuador | 1977 |
| SD of log GDP per capita, six countries, 1950 / 2022 | 0.75 / 1.20 |

## Question 1. Ranking the world three ways

![Figure 1](figures/fig1_ranks.svg)

| Country | I1 | I2 | I3 |
|---|---:|---:|---:|
| Finland | 5 | 5 | 5 |
| Israel | 45 | 46 | 41 |
| **Ecuador** | **67** | **62** | **67** |
| Algeria | 82 | 79 | 94 |
| Pakistan | 116 | 117 | 128 |
| Zimbabwe | 128 | 127 | 125 |

As the results show, changing the indicators moved my countries much more than changing the formula. From I1 to I2 the average move was only 1.8 places, but from I1 to I3 it was 5.2 places. Algeria fell from 82 to 94 and Pakistan from 116 to 128. The reason is correlation. The five scores in I1 mostly rise together, so a country that is good in one is usually good in the others, and the geometric mean has little imbalance to punish. Women’s labour force participation is almost unrelated to them, so adding it brings new information and reshuffles the order. My caveat is that one league table should not be read as the truth. A rank depends on what we put in it, and a few places of difference mean very little.

## Question 2. How the indicators move together

![Figure 2a](figures/fig2a_heatmap.svg)

![Figure 2b](figures/fig2b_profiles.svg)

(i) Female labour force participation is the least correlated indicator, with an average absolute correlation of only 0.04. So an index that includes it is mixing two different things, and a higher value does not always mean a more developed country.

(ii) As the heatmap shows, tertiary enrollment usually rises with income and internet use. Ecuador breaks this. Its tertiary score (0.68) is well above the median (0.54), but its GDP (0.75) and internet (0.77) scores are below the median.

(iii) I chose small multiples because each country’s shape is easy to read and to compare with the median. The weak point is that comparing two countries on one indicator is harder, as the eye has to jump between panels.

## Question 3. One country, four views

![Figure 3](figures/fig3_ecuador.svg)

(i) The log axis gives the truer picture, because equal slopes mean equal growth rates. The linear axis makes 2000–2014 look like by far the biggest boom. In fact the 1970s were faster, about 3.7% a year against 3.3%. The linear panel only looks steeper because the starting income was higher.

(ii) I chose 2000 because Ecuador adopted the US dollar that year after a serious crisis, so it is a natural new start. By 2014 the index reached 159 and in 2022 it was 147. If 2014 were the base, 2022 would be 92 and a reader would see mainly decline.

(iii) The centered moving average stops in 2020, as it needs two years on each side. It falls from 2018 to 2020. The HP trend runs up to 2022 and declines smoothly, spreading the 2020 shock over many years. Its end points are not very reliable, because no future data is there yet.

## Question 4. My countries among the world’s trajectories

![Figure 4a](figures/fig4a_trajectories.svg)

![Figure 4b](figures/fig4b_event_time.svg)

![Figure 4c](figures/fig4c_sigma.svg)

| Country | Doubling year |
|---|---:|
| Israel | 1964 |
| Finland | 1969 |
| Zimbabwe | 1972 |
| **Ecuador** | **1977** |
| Algeria | 1977 |
| Pakistan | 1983 |

(i) My six countries diverged. The standard deviation of log GDP per capita rose from 0.75 in 1950 to 1.20 in 2022. The world also diverged, from 0.94 to 1.27, so my group moved apart faster.

(ii) Figure 4a shows levels on calendar years, so it hides what happened after a similar milestone. Figure 4b shows that doubling the 1950 income did not promise further success. After 25 years Israel and Pakistan had roughly doubled again, but Ecuador had gained only 21% and Zimbabwe only 3%. In my opinion, sustaining growth is harder than achieving it once.

(iii) Six countries are too few and were not chosen randomly. One country can change the story: without Zimbabwe the 2022 figure is only 0.86 instead of 1.20. So this result should not be taken as a rule for the world.

## Data and method

All data are read directly from the [course repository](https://github.com/rafi-amiruddin/DVTE). No local copies are used.

| File | Used for |
|---|---|
| `wdi_multi.csv` | Questions 1–2: latest value of each indicator, 2019–2024 (137 countries) |
| `countries.csv` | Matching country codes (`iso3`) |
| `mpd2023.csv` | Questions 3–4: Maddison GDP per capita, 1950–2022 (141 countries) |

- **Scores:** `(x − min) / (max − min)`, cut at 0 and 1, with the goalposts in the assignment sheet. GDP per capita is scored in logs and under-5 mortality is reversed.
- **Indices:** I1 is the arithmetic mean of five scores, I2 is their geometric mean, I3 is I1’s five scores plus female labour force participation. Rank 1 is the highest.
- **Heatmap:** Spearman correlations, ordered by hierarchical clustering on `1 − ρ` (average linkage), with the least correlated indicator placed last.
- **Smoothing:** centered 5-year moving average and HP filter (λ = 100), both on log GDP per capita.
- **Doubling year:** first year with GDP per capita at least twice the 1950 value.
- **Standard deviation:** sample standard deviation (n − 1).

## How to run

```bash
pip install -r requirements.txt
python code/assignment2.py
```

An internet connection is needed. The script prints the reported numbers and saves all SVG figures in `figures/`.

## Repository structure

```
ECO346-A2-FA24-BED-058/
├── code/assignment2.py
├── figures/            (7 SVG files)
├── requirements.txt
└── README.md
```