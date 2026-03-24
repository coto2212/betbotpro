from betbotpro.markets.registry import build_market_registry


def test_registry_has_unique_market_ids():
    registry = build_market_registry()
    ids = [row["market_id"] for row in registry]
    assert len(ids) == len(set(ids))
