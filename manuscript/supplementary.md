# Supplementary Materials

## *Atsusa samusa mo higan made*: Statistical validation of a Japanese weather proverb across eight stations over 76 years

Mizuki Shirai

---

**Table S1.** Segmented regression summary for all eight stations (1950--2025). Breakpoints (BP) and confidence intervals (CI) are medians across 76 years. Slope change is the mean change in temperature trend at the breakpoint (°C/day). *R*² is the mean across years.

| Station | Season | Median BP (DOY) | Median 95% CI (DOY) | Mean slope change (°C/day) | Mean *R*² | *n* years |
|---------|--------|----------------:|---------------------:|---------------------------:|----------:|----------:|
| Sapporo | Spring | 56.5 | 40--92 | +0.215 | 0.841 | 76 |
| Sapporo | Autumn | 244.0 | 227--287 | −0.260 | 0.885 | 76 |
| Sendai | Spring | 60.0 | 42--92 | +0.186 | 0.800 | 76 |
| Sendai | Autumn | 242.5 | 225--262 | −0.261 | 0.873 | 76 |
| Tokyo | Spring | 65.0 | 42--102 | +0.156 | 0.779 | 76 |
| Tokyo | Autumn | 241.5 | 227--265 | −0.230 | 0.866 | 76 |
| Nagoya | Spring | 57.5 | 39--98 | +0.193 | 0.822 | 76 |
| Nagoya | Autumn | 240.0 | 231--262 | −0.242 | 0.908 | 76 |
| Osaka | Spring | 60.5 | 43--86 | +0.193 | 0.807 | 76 |
| Osaka | Autumn | 240.0 | 230--262 | −0.219 | 0.905 | 76 |
| Hiroshima | Spring | 59.5 | 36--92 | +0.211 | 0.814 | 76 |
| Hiroshima | Autumn | 241.0 | 232--272 | −0.203 | 0.911 | 76 |
| Fukuoka | Spring | 58.5 | 34--108 | +0.170 | 0.766 | 76 |
| Fukuoka | Autumn | 240.0 | 232--285 | −0.211 | 0.900 | 76 |
| Naha | Spring | 72.5 | 32--120 | +0.141 | 0.598 | 76 |
| Naha | Autumn | 261.0 | 248--295 | −0.121 | 0.824 | 76 |

---

**Table S2.** Sensitivity analysis: restricted (±60-day window) vs. unrestricted PELT change point selection. The unrestricted method selects the change point nearest to each equinox from all PELT-detected points across the full year, without any search window restriction.

| Station | Season | N years | Median offset (restricted) | Median offset (unrestricted) | Identical results |
|---------|--------|--------:|---------------------------:|-----------------------------:|------------------:|
| Sapporo | Spring | 76 | +10.0 | +10.0 | 100% |
| Sapporo | Autumn | 76 | +4.0 | +4.0 | 100% |
| Sendai | Spring | 76 | +15.0 | +15.0 | 100% |
| Sendai | Autumn | 76 | +6.0 | +6.0 | 100% |
| Tokyo | Spring | 76 | +10.0 | +10.0 | 100% |
| Tokyo | Autumn | 76 | +1.0 | +1.0 | 100% |
| Nagoya | Spring | 76 | +5.0 | +5.0 | 100% |
| Nagoya | Autumn | 76 | +3.5 | +3.5 | 100% |
| Osaka | Spring | 76 | +10.0 | +10.0 | 100% |
| Osaka | Autumn | 76 | +3.0 | +3.0 | 100% |
| Hiroshima | Spring | 76 | +10.0 | +10.0 | 100% |
| Hiroshima | Autumn | 76 | +3.5 | +3.5 | 100% |
| Fukuoka | Spring | 76 | +10.0 | +10.0 | 100% |
| Fukuoka | Autumn | 76 | +3.0 | +3.0 | 100% |
| Naha | Spring | 74 | +15.0 | +15.0 | 100% |
| Naha | Autumn | 74 | +13.5 | +13.5 | 100% |

*Note: Of 608 total station-year combinations, 606 yielded valid transition offsets under the restricted (±60-day) method (two Naha years had no change point within the window). Among these 606 comparable cases, restricted and unrestricted methods produced identical results, indicating that the search window restriction did not introduce bias.*

---

**Table S3.** Hamed-Rao modified Mann-Kendall test results with variance correction for autocorrelation, compared with original Mann-Kendall.

| Station | Season | Original *p* | Modified *p* | Sen's slope (d/yr) | Original sig. | Modified sig. |
|---------|--------|-------------:|-------------:|-------------------:|:-------------:|:-------------:|
| Sapporo | Spring | 0.233 | 0.233 | 0.000 | No | No |
| Sapporo | Autumn | 0.003 | 0.008 | +0.160 | Yes | Yes |
| Sendai | Spring | 0.578 | 0.578 | 0.000 | No | No |
| Sendai | Autumn | 0.061 | 0.061 | +0.104 | No | No |
| Tokyo | Spring | 0.986 | 0.988 | 0.000 | No | No |
| Tokyo | Autumn | 0.092 | 0.111 | +0.031 | No | No |
| Nagoya | Spring | 0.665 | 0.665 | 0.000 | No | No |
| Nagoya | Autumn | 0.012 | 0.006 | +0.122 | Yes | Yes |
| Osaka | Spring | 0.853 | 0.804 | 0.000 | No | No |
| Osaka | Autumn | 0.012 | 0.012 | +0.118 | Yes | Yes |
| Hiroshima | Spring | 0.396 | 0.396 | 0.000 | No | No |
| Hiroshima | Autumn | 0.052 | 0.047 | +0.114 | No | Yes |
| Fukuoka | Spring | 0.203 | 0.240 | −0.087 | No | No |
| Fukuoka | Autumn | 0.005 | <0.001 | +0.181 | Yes | Yes |
| Naha | Spring | 0.800 | 0.560 | 0.000 | No | No |
| Naha | Autumn | 0.134 | 0.134 | +0.093 | No | No |

*Note: The modified test applies the Hamed and Rao (1998) correction for autocorrelation in the variance of the S statistic. Hiroshima autumn gained significance under the modified test. All four originally significant trends remained significant.*
