# Literature Review: Weather Proverb Verification Studies

## Direct Comparators (Weather folklore verification)

### 1. Matczak et al. 2020 — Polish weather proverbs
- **Citation:** Matczak P, Graczyk D, Choryński A, Pińskwar I, Takacs V. Temperature Forecast Accuracies of Polish Proverbs. *Weather, Climate, and Society*. 2020;12(3):405-419.
- **DOI:** 10.1175/WCAS-D-19-0086.1
- **Journal:** Weather, Climate, and Society (AMS) — **OUR TARGET JOURNAL**
- **Proverbs tested:** 28 selected from 1,940+ corpus (all with testable if-then structure)
- **Data:** Daily min/max/mean temperature, 20 stations in Poland + neighbors, 1951-2012
- **Methods:** 2x2 contingency tables, Heidke Skill Score (HSS), POD, FAR, Generalized Linear Mixed Models for spatial/temporal trends
- **Key results:**
  - Overall HSS = 0.01 (barely above chance), POD = 0.25, FAR = 0.59
  - 16/28 positive HSS; only 8 exceeded 0.1; best single HSS = 0.47
  - Accuracy declined over time (climate change effect)
  - Eastern/northern stations performed better (proverbs originated further east)
- **Limitations:** Binary coding of qualitative proverbs is subjective; post-WWII border shift means proverbs originated for climates now in Belarus/Lithuania/Ukraine; climate change and geographic mismatch confounded
- **Relevance to our study:** Direct methodological precedent in our target journal. Our approach (change point detection) is more sophisticated than their contingency table approach.

### 2. Škvareninová et al. 2022 — Ice Saints (Eisheilige)
- **Citation:** Škvareninová J, Lukasová V, Borsányi P, Kvas A, Vido J, Štefková J, Škvarenina J. The effect of climate change on spring frosts and flowering of *Crataegus laevigata* — The indicator of the validity of the weather lore about "The Ice Saints." *Ecological Indicators*. 2022;143:109442.
- **DOI:** 10.1016/j.ecolind.2022.109688 (PII: S1470160X2201161X)
- **Proverb tested:** "Frost on the Ice Saints burns all the flowers" (May 11-14 frost risk)
- **Data:** Frost occurrence at 0.05m and 2.0m heights, hawthorn flowering phenology (BBCH scale), 5 stations in Slovakia at 160-700m a.s.l., 1987-2016
- **Methods:** Linear trend analysis of phenological dates, frost probability during Ice Saints window (8-18 May)
- **Key results:**
  - Flowering advanced 3.6-6.2 days/decade (altitude-dependent)
  - Frost probability during Ice Saints window remains high at most altitudes
  - Climate-change paradox: earlier flowering now overlaps MORE with frost window at lower altitudes
  - Lore remains physically valid but mechanism reshaped by warming
- **Limitations:** 30-year period only; single indicator species; limited to Slovakia
- **Relevance:** Shows how climate change can both validate AND shift the meaning of weather folklore. Our temporal analysis can test similar dynamics.

### 3. Chen et al. 2025 — Chinese lunisolar agronomy proverb
- **Citation:** Chen S, Huang Y, Shao C, Shen B, Shuai Y. Assessing the scientific basis and regional applicability of a Chinese agrometeorological proverb in a warming climate. *Frontiers in Environmental Science*. 2025;13:1661905.
- **DOI:** 10.3389/fenvs.2025.1661905
- **Proverb tested:** "The heat of Dog Days on double Beginning of Spring of the Lunar Years" (double Lìchūn → hotter Dog Days)
- **Data:** China Surface Climate Data Daily V3.0, 699 stations, 1966-2019
- **Methods:** 5th-degree polynomial least-square fitting (R² ≈ 0.90), Temperature-Humidity Index, threshold classification (>65% days exceeding criterion), comparative BSLY vs Normal Years
- **Key results:**
  - RW (Rapid Warming) criterion met across 60.6% of China's area; strongest in origin region (Jiangsu-Zhejiang-Shanghai, 35.8%)
  - DDH (Dog Days Heat) prediction applied to 15.9% of China's total area (67.2% of southern region)
  - BSLY show 23.5% more pronounced spring warming
  - Non-conforming: high latitude/elevation regions (32.4% of area)
- **Limitations:** Regional heterogeneity; **no classical hypothesis testing (no p-values reported anywhere)**; no field studies; polynomial fitting is descriptive, not mechanistic
- **Strengths we should acknowledge:** Massive spatial coverage (699 stations), THI as perceptual temperature metric, clear regional classification framework (strong/moderate/weak/non-conforming)
- **Relevance:** Demonstrates regional variation in proverb validity — our 8-station latitudinal analysis mirrors this approach. Their lack of formal statistical testing is a key weakness we improve on (PELT + bootstrap CI + Mann-Kendall). Our change point detection directly answers "when does the season transition?" rather than fitting a smooth curve. Discussion point: their "RW" warming period (31-46 days post-Beginning of Spring) maps loosely to our spring equinox transition window.

## Research Gap Confirmation

- **No peer-reviewed paper exists** verifying 「暑さ寒さも彼岸まで」
- Searched: PubMed, Web of Science, CiNii, J-STAGE (English and Japanese keywords)
- Only non-academic references:
  - WeatherNews (2020): 10-year informal check, "roughly holds"
  - Yahoo News Expert (2024): argues meaning shifted under warming

## Introduction Citation Map

| Paragraph | Topic | Citations |
|-----------|-------|-----------|
| Opening | Weather proverbs as traditional knowledge | General introduction |
| Gap 1 | Statistical verification in other countries | Matczak 2020, Škvareninová 2022, Chen 2025 |
| Gap 2 | No formal study on Japanese weather proverbs | Gap statement + CiNii/J-STAGE search description |
| Equinox significance | Astronomical and cultural context of Higan | Japanese cultural sources |
| Climate change | Proverb validity under warming climate | Matczak 2020 (declining accuracy), Škvareninová 2022 (paradox), Chen 2025 (regional shift) |
| Our approach | Change point detection as novel method | PELT: Killick et al. 2012; Segmented regression refs |

## Methods References (to verify)

- **PELT algorithm:** Killick R, Fearnhead P, Eckley IA. Optimal Detection of Changepoints with a Linear Computational Cost. *JASA*. 2012;107(500):1590-1598.
- **ruptures library:** Truong C, Oudre L, Vayatis N. Selective review of offline change point detection methods. *Signal Processing*. 2020;167:107299.
- **Mann-Kendall test:** Mann HB. Nonparametric Tests Against Trend. *Econometrica*. 1945;13(3):245-259. Kendall MG. *Rank Correlation Methods*. 1948.
- **STL decomposition:** Cleveland RB, Cleveland WS, McRae JE, Terpenning I. STL: A Seasonal-Trend Decomposition Procedure Based on Loess. *Journal of Official Statistics*. 1990;6(1):3-73.
