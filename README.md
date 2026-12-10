# Capital Flows and Financial Stability in ASEAN Economies

Panel-data study of what is statistically associated with foreign direct investment (FDI) inflows across six ASEAN economies, 2000–2025. Built in Python.

**Question:** how are GDP growth, bank lending interest rates and government effectiveness associated with FDI net inflows (% of GDP) in Singapore, Malaysia, Thailand, Indonesia, the Philippines and Viet Nam?

**Short answer:** GDP growth is the only variable with a consistently positive and significant association with FDI/GDP. Lending rates are not significant at 5% in any model. Government effectiveness is significant with country fixed effects but loses significance once year effects are added, and it is sensitive to whether Singapore is included. These are associations, not causal effects.

## Key results

Dependent variable: FDI net inflows, % of GDP. N = 136 country-years (156 before dropping missing values), 6 countries.

| | Country FE | Two-way FE | Two-way FE (Driscoll–Kraay) | Random effects |
|---|---|---|---|---|
| GDP growth | 0.292 (p=0.023) | 0.559 (p=0.015) | 0.559 (p=0.030) | 0.291 (p=0.003) |
| Lending interest rate | 0.078 (p=0.562) | 0.429 (p=0.053) | 0.429 (p=0.110) | 0.173 (p=0.294) |
| Government effectiveness | 1.800 (p=0.043) | −0.355 (p=0.801) | −0.355 (p=0.772) | 3.128 (p=0.010) |

Hausman test (country FE vs random effects): statistic 5.84, p = 0.12. Variance inflation factors are all below 1.7.

![Coefficient estimates](figures/coefficient_plot.png)

### Robustness and sensitivity

| Check | GDP growth | Gov. effectiveness |
|---|---|---|
| Two-way FE, excluding Singapore | 0.340 (p<0.001) | 1.783 (p=0.020) |
| Two-way FE, excluding 2020–21 | 0.400 (p=0.086) | −0.116 (p=0.932) |
| Country FE, GDP growth lagged one year | −0.153 (p=0.377) | 2.686 (p=0.003) |

Full tables: [`results/main_results.csv`](results/main_results.csv), [`results/robustness_checks.csv`](results/robustness_checks.csv) and [`results/regression_results.txt`](results/regression_results.txt).

What I take from this:
- The growth–FDI relationship is contemporaneous. Lagging growth by one year removes it, so the data do not show growth "pulling in" later FDI.
- The government effectiveness result is fragile. Its pooled correlation with FDI (0.81) is driven largely by Singapore, and its within-country variation is small.
- The cost of lending is a weak lens for FDI in this sample.

## Data

World Bank data, downloaded and last updated on 11 November 2026.

| Variable | Indicator | Code |
|---|---|---|
| FDI_GDP | Foreign direct investment, net inflows (% of GDP) | BX.KLT.DINV.WD.GD.ZS (WDI) |
| GDP_Growth | GDP growth (annual %) | NY.GDP.MKTP.KD.ZG (WDI) |
| Interest_Rate | Lending interest rate (%) | FR.INR.LEND (WDI) |
| Gov_Effectiveness | Government Effectiveness, governance estimate (about −2.5 to +2.5) | GOV_WGI_GE_EST (WGI, 2025 revision) |

Missing values are not imputed. Lending rates are missing for 14 country-years (Philippines 2020–25, Singapore 2022–25, Thailand 2002–03, Viet Nam 2024–25). Government effectiveness has no 2001 value for any country. The cleaned panel is in [`data/asean_panel.csv`](data/asean_panel.csv).

## Methods

1. Country fixed effects, which control for anything constant within a country.
2. Two-way fixed effects (country and year), which also control for shocks common to all six economies.
3. Driscoll–Kraay standard errors on the two-way model, robust to cross-sectional and serial correlation.
4. Random effects, with a Hausman test against country fixed effects.
5. Sensitivity checks: excluding Singapore, excluding 2020–21, lagging GDP growth.

Standard errors clustered by country are not reported, because six clusters are too few for reliable inference (Cameron, Gelbach and Miller, 2008).

## Reproduce

```bash
git clone https://github.com/Kaheesha-Ahmed/asean-capital-flows-fdi.git
cd asean-capital-flows-fdi
pip install -r requirements.txt
python src/asean_analysis.py
```

Outputs are written to `results/` and `figures/`. Tested with Python 3.12.

## Repository structure

```
data/asean_panel.csv        cleaned country-year panel
src/asean_analysis.py       all models, tests, robustness checks and figure
results/                    regression output and tables
figures/                    coefficient plot and chart exports
report/                     full written report (PDF)
```

## Charts

Interactive versions (Datawrapper): [GDP growth](https://www.datawrapper.de/_/lfSvw/) · [FDI net inflows](https://www.datawrapper.de/_/N5FiU/) · [Lending interest rates](https://www.datawrapper.de/_/M1L97/) · [Government effectiveness](https://www.datawrapper.de/_/mcz4P/)

![FDI net inflows](figures/chart2_fdi.png)
![GDP growth](figures/chart1_gdp_growth.png)
![Lending interest rates](figures/chart3_lending_rate.png)
![Government effectiveness](figures/chart4_gov_effectiveness.png)

## Limitations

- Six countries and 136 usable observations limit statistical power.
- No causal identification: omitted variables and reverse causality are likely.
- Singapore is an outlier, and official FDI statistics for financial hubs can include pass-through flows (Damgaard, Elkjaer and Johannesen, 2019).
- The lending rate is a level, not a differential against US or regional rates.
- The study covers FDI only, not portfolio flows or other financial-stability channels.

## Sources

- World Bank, World Development Indicators and Worldwide Governance Indicators (CC BY-4.0).
- Asiedu (2006), *The World Economy*. Blonigen and Piger (2014), *Canadian Journal of Economics*. Cameron, Gelbach and Miller (2008), *Review of Economics and Statistics*. Damgaard, Elkjaer and Johannesen (2019), *Finance & Development*. Driscoll and Kraay (1998), *Review of Economics and Statistics*. Hausman (1978), *Econometrica*. Hoechle (2007), *Stata Journal*. Full references are in the report.

## Author

Kaheesha-Ahmed·www.linkedin.com/in/kaheesha-ahmed-2a6136260
