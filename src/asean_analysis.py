"""
ASEAN Capital Flows & Financial Stability
=========================================
Panel regressions of FDI net inflows (% of GDP) on GDP growth, the bank
lending interest rate and government effectiveness for six ASEAN economies
(Singapore, Malaysia, Thailand, Indonesia, Philippines, Viet Nam), 2000-2025.

Run from the repository root:

    python src/asean_analysis.py

Outputs are written to results/ and figures/.
"""
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from linearmodels.panel import PanelOLS, RandomEffects
from scipy.stats import chi2
from statsmodels.stats.outliers_influence import variance_inflation_factor

from linearmodels.shared.exceptions import MissingValueWarning

warnings.filterwarnings("ignore", category=MissingValueWarning)
warnings.filterwarnings("ignore", category=FutureWarning)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "asean_panel.csv"
RESULTS = ROOT / "results"
FIGURES = ROOT / "figures"
RESULTS.mkdir(exist_ok=True)
FIGURES.mkdir(exist_ok=True)

REGRESSORS = ["GDP_Growth", "Interest_Rate", "Gov_Effectiveness"]
VARIABLES = ["FDI_GDP"] + REGRESSORS
RHS = " + ".join(REGRESSORS)

# ------------------------------------------------------------------
# 1. Load data and set the panel index
# ------------------------------------------------------------------
df = pd.read_csv(DATA)
for col in ["Year"] + VARIABLES:
    df[col] = pd.to_numeric(df[col], errors="coerce")
df = df.set_index(["Country_Code", "Year"]).sort_index()

# ------------------------------------------------------------------
# 2. Descriptive statistics and correlations
# ------------------------------------------------------------------
descriptives = df[VARIABLES].describe().T[["count", "mean", "std", "min", "max"]]
correlations = df[VARIABLES].corr()  # pairwise-complete observations


def fit(formula, data, cov="robust"):
    """Fit a PanelOLS model; cov in {'robust', 'dk', 'unadjusted'}."""
    model = PanelOLS.from_formula(formula, data=data)
    if cov == "dk":
        return model.fit(cov_type="kernel", kernel="bartlett")  # Driscoll-Kraay
    return model.fit(cov_type=cov)


FE = f"FDI_GDP ~ 1 + {RHS} + EntityEffects"
TWFE = FE + " + TimeEffects"

# ------------------------------------------------------------------
# 3. Main models
# ------------------------------------------------------------------
m1 = fit(FE, df)                  # country fixed effects
m2 = fit(TWFE, df)                # country + year fixed effects
m3 = fit(TWFE, df, cov="dk")      # two-way FE, Driscoll-Kraay SEs
m_re = RandomEffects.from_formula(f"FDI_GDP ~ 1 + {RHS}", data=df).fit()

# ------------------------------------------------------------------
# 4. Hausman test: country FE vs random effects
# ------------------------------------------------------------------
m1_classic = fit(FE, df, cov="unadjusted")
b = m1_classic.params.loc[REGRESSORS] - m_re.params.loc[REGRESSORS]
V = m1_classic.cov.loc[REGRESSORS, REGRESSORS] - m_re.cov.loc[REGRESSORS, REGRESSORS]
hausman_stat = float(b.T @ np.linalg.pinv(V) @ b)
hausman_p = float(chi2.sf(hausman_stat, len(REGRESSORS)))

# ------------------------------------------------------------------
# 5. Preliminary VIF (pooled; not on within-transformed data)
# ------------------------------------------------------------------
X = sm.add_constant(df[REGRESSORS].dropna())
vif = pd.DataFrame(
    {"Variable": X.columns,
     "VIF": [variance_inflation_factor(X.values, i) for i in range(X.shape[1])]}
)

# ------------------------------------------------------------------
# 6. Robustness and sensitivity checks
# ------------------------------------------------------------------
def tidy(res, label, n_label=None):
    rows = []
    for var in REGRESSORS:
        rows.append({
            "Check": label, "N": int(res.nobs), "Variable": var,
            "Coef": res.params[var], "SE": res.std_errors[var],
            "p_value": res.pvalues[var],
        })
    return rows


robust_rows = []
no_sgp = df.drop("SGP", level=0)
robust_rows += tidy(fit(FE, no_sgp), "Country FE, excluding Singapore")
robust_rows += tidy(fit(TWFE, no_sgp), "Two-way FE, excluding Singapore")

no_covid = df[~df.index.get_level_values("Year").isin([2020, 2021])]
robust_rows += tidy(fit(FE, no_covid), "Country FE, excluding 2020-21")
robust_rows += tidy(fit(TWFE, no_covid), "Two-way FE, excluding 2020-21")

lag = df.copy()
lag["GDP_Growth_L1"] = lag.groupby(level=0)["GDP_Growth"].shift(1)
res_lag = fit(
    "FDI_GDP ~ 1 + GDP_Growth_L1 + Interest_Rate + Gov_Effectiveness + EntityEffects", lag
)
for var in ["GDP_Growth_L1", "Interest_Rate", "Gov_Effectiveness"]:
    robust_rows.append({
        "Check": "Country FE, GDP growth lagged one year", "N": int(res_lag.nobs),
        "Variable": var, "Coef": res_lag.params[var],
        "SE": res_lag.std_errors[var], "p_value": res_lag.pvalues[var],
    })
robustness = pd.DataFrame(robust_rows)

# ------------------------------------------------------------------
# 7. Save tables
# ------------------------------------------------------------------
def column(res, name):
    out = pd.DataFrame({"Coef": res.params, "SE": res.std_errors, "p_value": res.pvalues})
    out.insert(0, "Model", name)
    return out.loc[["Intercept"] + REGRESSORS].reset_index(names="Variable")


main_table = pd.concat([
    column(m1, "Country FE"),
    column(m2, "Two-way FE"),
    column(m3, "Two-way FE, Driscoll-Kraay"),
    column(m_re, "Random effects"),
])
main_table.round(4).to_csv(RESULTS / "main_results.csv", index=False)
robustness.round(4).to_csv(RESULTS / "robustness_checks.csv", index=False)

with open(RESULTS / "regression_results.txt", "w", encoding="utf-8") as f:
    f.write("ASEAN CAPITAL FLOWS & FINANCIAL STABILITY, 2000-2025\n")
    f.write("\nDESCRIPTIVE STATISTICS\n" + descriptives.round(3).to_string())
    f.write("\n\nCORRELATION MATRIX (pairwise-complete)\n" + correlations.round(3).to_string())
    f.write("\n\nCOUNTRY FIXED-EFFECTS MODEL\n" + str(m1.summary))
    f.write("\n\nTWO-WAY FIXED-EFFECTS MODEL\n" + str(m2.summary))
    f.write("\n\nDRISCOLL-KRAAY ROBUSTNESS MODEL\n" + str(m3.summary))
    f.write("\n\nRANDOM-EFFECTS MODEL\n" + str(m_re.summary))
    f.write(f"\n\nHAUSMAN TEST (country FE vs RE)\nStatistic: {hausman_stat:.4f}\nP-value: {hausman_p:.4f}\n")
    f.write("\nPRELIMINARY VIF\n" + vif.round(3).to_string(index=False))
    f.write("\n\nROBUSTNESS CHECKS\n" + robustness.round(4).to_string(index=False))

# ------------------------------------------------------------------
# 8. Figure: coefficients with 95% confidence intervals
# ------------------------------------------------------------------
models = {"Country FE": m1, "Two-way FE": m2, "Two-way FE (DK)": m3, "Random effects": m_re}
labels = {"GDP_Growth": "GDP growth", "Interest_Rate": "Lending interest rate",
          "Gov_Effectiveness": "Government effectiveness"}
fig, axes = plt.subplots(1, 3, figsize=(13, 4))
for ax, var in zip(axes, REGRESSORS):
    names = list(models)
    est = [models[n].params[var] for n in names]
    err = [1.96 * models[n].std_errors[var] for n in names]
    ax.errorbar(est, range(len(names)), xerr=err, fmt="o", capsize=4)
    ax.axvline(0, color="grey", lw=1, ls="--")
    ax.set_yticks(range(len(names)))
    ax.set_yticklabels(names if var == REGRESSORS[0] else [])
    ax.invert_yaxis()
    ax.set_title(labels[var])
    ax.set_xlabel("Effect on FDI/GDP (percentage points)")
fig.suptitle("FDI net inflows (% of GDP): coefficient estimates with 95% confidence intervals", y=1.02)
fig.tight_layout()
fig.savefig(FIGURES / "coefficient_plot.png", dpi=200, bbox_inches="tight")

print("Analysis complete. See results/ and figures/.")
print(f"Hausman statistic: {hausman_stat:.4f} (p = {hausman_p:.4f})")
