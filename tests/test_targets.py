import pandas as pd

from betbotpro.markets.targets import target_goals_over


def test_target_goals_over():
    df = pd.DataFrame({"FTHG": [2], "FTAG": [1]})
    assert int(target_goals_over(df, 2.5).iloc[0]) == 1
