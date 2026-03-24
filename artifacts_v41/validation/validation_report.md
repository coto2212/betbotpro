# BetBotPro v4.1 validation report

- markets evaluados: 18
- markets validated: 0
- markets live_enabled: 0

## Top markets

| market_id            | family     | selection_key   |   line | quality_status   | operational_status   | live_enabled   |   sample_size_validation |     brier |   log_loss |   hit_rate |   calibration_error |   n_windows | notes                                |
|:---------------------|:-----------|:----------------|-------:|:-----------------|:---------------------|:---------------|-------------------------:|----------:|-----------:|-----------:|--------------------:|------------:|:-------------------------------------|
| corners_ou_over_8_5  | corners_ou | over            |    8.5 | training         | live_blocked         | False          |                     5306 | 0.0408757 |   0.172693 |          1 |            0.145889 |           8 | walk-forward heurístico inicial v4.1 |
| corners_ou_under_8_5 | corners_ou | under           |    8.5 | training         | live_blocked         | False          |                     5306 | 0.0408757 |   0.172693 |          1 |            0.145889 |           8 | walk-forward heurístico inicial v4.1 |
| corners_ou_over_9_5  | corners_ou | over            |    9.5 | training         | live_blocked         | False          |                     5306 | 0.0418226 |   0.177765 |          1 |            0.150416 |           8 | walk-forward heurístico inicial v4.1 |
| corners_ou_under_9_5 | corners_ou | under           |    9.5 | training         | live_blocked         | False          |                     5306 | 0.0418226 |   0.177765 |          1 |            0.150416 |           8 | walk-forward heurístico inicial v4.1 |
| goals_ou_over_4_5    | goals_ou   | over            |    4.5 | training         | live_blocked         | False          |                     5306 | 0.0449448 |   0.194829 |          1 |            0.165583 |           8 | walk-forward heurístico inicial v4.1 |
| goals_ou_under_4_5   | goals_ou   | under           |    4.5 | training         | live_blocked         | False          |                     5306 | 0.0449448 |   0.194829 |          1 |            0.165583 |           8 | walk-forward heurístico inicial v4.1 |
| match_odds_draw      | match_odds | draw            |  nan   | training         | live_blocked         | False          |                     5306 | 0.0563295 |   0.217885 |          1 |            0.180601 |           8 | walk-forward heurístico inicial v4.1 |
| goals_ou_over_3_5    | goals_ou   | over            |    3.5 | training         | live_blocked         | False          |                     5306 | 0.0667597 |   0.266402 |          1 |            0.222548 |           8 | walk-forward heurístico inicial v4.1 |
| goals_ou_under_3_5   | goals_ou   | under           |    3.5 | training         | live_blocked         | False          |                     5306 | 0.0667597 |   0.266402 |          1 |            0.222548 |           8 | walk-forward heurístico inicial v4.1 |
| goals_ou_over_1_5    | goals_ou   | over            |    1.5 | training         | live_blocked         | False          |                     5306 | 0.0691596 |   0.268686 |          1 |            0.223011 |           8 | walk-forward heurístico inicial v4.1 |