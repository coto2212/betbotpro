# BetBotPro v4.4

## Qué cambia

- La búsqueda de policies ya no premia policies vacías con `0 picks`.
- Si no existe una policy claramente positiva, el sistema elige la mejor policy con picks reales.
- Se amplía el grid de búsqueda:
  - `min_edge`
  - `min_ev`
  - `min_model_prob`
  - `max_odds`
  - `min_market_roi`
  - `max_picks_per_window`
- Se añaden policies tipo captura + recorte (`top60`, `top30`, `top12`) para mejorar ROI sobre las mejores oportunidades.
- Se exporta a `market_state` el campo `policy_max_picks_per_window`.

## Objetivo de esta versión

Evitar que el autotune termine otra vez en una policy muerta sin picks y forzar una salida utilizable para seguir afinando el motor live.

## Qué mirar tras entrenar

- `artifacts_quant\\validation\\best_policy.json`
- `artifacts_quant\\validation\\policy_leaderboard.csv`
- `artifacts_quant\\validation\\best_policy_picks.csv`
- `artifacts_quant\\logs\\train.log`
