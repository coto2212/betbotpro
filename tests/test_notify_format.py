from betbotpro.utils.notify import format_pick_message


def test_notify_format():
    text = format_pick_message({"home_team": "A", "away_team": "B", "market_id": "goals_ou_over_2_5"})
    assert "A vs B" in text
