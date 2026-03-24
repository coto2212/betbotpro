import pandas as pd

from betbotpro.models.goals_poisson import fit_goals_poisson_model
from betbotpro.models.match_odds_model import fit_match_odds_model, predict_match_odds_probabilities


def test_match_odds_model_predicts_probabilities():
    df = pd.read_csv("data/historical.csv").head(800)
    goals = fit_goals_poisson_model(df)
    model = fit_match_odds_model(df, goals)
    row = df.iloc[0]
    probs = predict_match_odds_probabilities(model, goals, row["league"], row["home"], row["away"])
    assert 0.99 <= probs["match_odds_home"] + probs["match_odds_draw"] + probs["match_odds_away"] <= 1.01
    assert 0 < probs["draw_no_bet_home"] < 1
