# BetBotPro v4.2 — mejoras cuantitativas integradas

## Qué se cambió

- `train` ahora ejecuta un **autotune walk-forward cuantitativo**.
- Se prueban varias **variantes del modelo de goles**:
  - balanced
  - defensive
  - aggressive
- Se compara por mercado la mejor variante usando:
  - brier
  - log loss
  - calibration error
- Se busca una **política ganadora** de entrada con grid search sobre:
  - `min_edge`
  - `min_ev`
  - `min_model_prob`
  - `max_odds`
- El selector live ya no usa solo `ev + edge`, sino también:
  - ROI histórico del mercado
  - estabilidad por ventanas
  - error de calibración
  - objective score
- `market_state.csv` ahora guarda métricas cuantitativas mucho más útiles para filtrar picks.

## Archivos principales modificados

- `src/betbotpro/autotune.py`
- `src/betbotpro/pipeline_train.py`
- `src/betbotpro/strategy/selector.py`
- `src/betbotpro/live/scorer.py`
- `src/betbotpro/validation/market_state_builder.py`
- `src/betbotpro/models/goals_poisson.py`

## Qué genera `train`

Además de los artefactos previos, ahora también genera:

- `validation/autotune_predictions.csv`
- `validation/policy_leaderboard.csv`
- `validation/best_policy.json`
- `reports/autotune_report.md`
- `market_state/best_policy.json`

## Limitación importante

La búsqueda de profit real depende de disponer de cuotas históricas por mercado.
En el histórico entregado, la optimización de profit está mejor soportada en `Over/Under 2.5`, porque es donde sí hay columnas de cuotas históricas.
El resto de mercados se optimizan sobre calidad probabilística y robustez walk-forward.
