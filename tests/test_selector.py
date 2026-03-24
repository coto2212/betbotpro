import pandas as pd

from betbotpro.strategy.selector import select_top_candidates


def test_selector_limit():
    df = pd.DataFrame({"selection_score": [1, 2, 3]})
    assert len(select_top_candidates(df, limit=2)) == 2
