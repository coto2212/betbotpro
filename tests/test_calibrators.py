import pandas as pd

from betbotpro.models.calibrators import fit_market_calibrators, calibrate_market_probability


def test_fit_calibrators_and_apply():
    df = pd.read_csv("data/historical.csv").head(600)
    cals = fit_market_calibrators(df, method="sigmoid")
    p = calibrate_market_probability(0.55, "goals_ou_over_2_5", cals)
    assert 0.0 < p < 1.0
