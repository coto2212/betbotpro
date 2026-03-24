from betbotpro.strategy.risk import cap_stake


def test_cap_stake_positive():
    assert cap_stake(250) > 0
