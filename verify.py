"""Recompute the primary regression using NumPy instead of the statsmodels formula API."""
import numpy as np
import pandas as pd
from scipy.stats import norm

data = pd.read_csv("data/panel.csv.gz").dropna(subset=["j", "f"])
data["share"] = 100 * data.j / (data.j + data.f)
base = data.loc[data.yr == 2022].copy()
# Determine rare specialties before filtering for follow-up.
counts = base.spec.value_counts()
base["group"] = base.spec.where(base.spec.map(counts) >= 50, "Other")
follow = data.loc[data.yr == 2023, ["id", "share"]].rename(columns={"share": "outcome"})
sample = base.merge(follow, on="id", validate="one_to_one")
indicators = pd.get_dummies(sample.group, drop_first=True, dtype=float)
X = np.column_stack([np.ones(len(sample)), sample.jm > 0, sample.fm > 0,
                     sample.share, np.log(sample.j + sample.f), indicators])
y = sample.outcome.to_numpy()
# QR decomposition solves least squares and gives leverage from the rows of Q.
Q, R = np.linalg.qr(X, mode="reduced")
inverse = np.linalg.solve(R, Q.T)
beta = inverse @ y
leverage = (Q**2).sum(axis=1)
# HC3 inflates residuals for high-leverage observations.
adjusted = (y - X @ beta) / (1 - leverage)
se = np.linalg.norm(inverse[1] * adjusted)
margin = norm.ppf(0.975) * se
observed = [len(y), beta[1], beta[1]-margin, beta[1]+margin, 2*norm.sf(abs(beta[1]/se))]
ref = pd.read_csv("results/models.csv").set_index("model")
expected = ref.loc["Adjusted", ["n", "coefficient_pp", "low", "high", "p"]]
np.testing.assert_allclose(observed, expected.to_numpy(float), rtol=1e-8, atol=1e-10)
print(f"NumPy verification passed for {len(y):,} prescribers. Estimate {beta[1]:.4f} pp, "
      f"95% CI [{observed[2]:.4f}, {observed[3]:.4f}], p={observed[4]:.5f}")
