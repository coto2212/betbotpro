# BetBotPro v4.1 — mejoras aplicadas

## Validación realizada
- `pytest -q` → 12 passed
- `python -m betbotpro.cli doctor` → OK
- `python -m betbotpro.cli train --historical data/historical.csv --out-dir artifacts_v41` → OK
- `python -m betbotpro.cli backtest --historical data/historical.csv --out-dir artifacts_v41` → OK
- `run_live(Path("artifacts_v41"), send_telegram=False)` sobre snapshots locales → OK

## Mejoras funcionales
- Compatibilidad restaurada con tests legacy:
  - `format_pick_message()`
  - `cap_stake()`
  - `select_top_candidates(..., limit=...)`
- `pipeline_backtest.py` ya no es placeholder:
  - walk-forward
  - simulación de picks OU 2.5
  - CSV de picks simulados
  - CSV de métricas por mercado
  - reporte Markdown
- `pipeline_train.py` reforzado:
  - entrena `goals_poisson.json`
  - entrena `match_odds_model.json`
  - entrena `corners_model.json`
  - genera `calibrators.json`
  - genera manifests
  - genera `validation_report.md`
- `betfair_normalize.py` mejorado:
  - mapper de competiciones externo
  - soporte `OVER_UNDER_15`
  - normalización robusta de nombres
  - carga modelo 1X2/DNB
  - aplica calibración por mercado en live
- `market_evaluator.py` y `targets.py` ahora soportan tanto columnas legacy
  (`FTHG`, `FTAG`, `HC`, `AC`) como columnas del dataset actual
  (`goals_home`, `goals_away`, `corners_home`, `corners_away`).

## Módulos implementados
- `src/betbotpro/models/calibrators.py`
- `src/betbotpro/models/match_odds_model.py`
- `src/betbotpro/models/corners_ml.py`
- `src/betbotpro/models/model_store.py`
- `src/betbotpro/data/competition_mapper.py`

## Artefactos nuevos generados
- `artifacts_v41/models/goals_poisson.json`
- `artifacts_v41/models/match_odds_model.json`
- `artifacts_v41/models/corners_model.json`
- `artifacts_v41/models/manifest.json`
- `artifacts_v41/calibration/calibrators.json`
- `artifacts_v41/calibration/manifest.json`
- `artifacts_v41/validation/market_metrics.csv`
- `artifacts_v41/validation/market_metrics.json`
- `artifacts_v41/validation/backtest_market_metrics.csv`
- `artifacts_v41/validation/simulated_picks.csv`
- `artifacts_v41/validation/validation_report.md`
- `artifacts_v41/reports/backtest_report.md`

## Observación honesta
El backtest walk-forward ya es funcional, pero en esta base sigue siendo más fuerte en
mercados de goles que en el resto. En la validación ejecutada, el ROI agregado del
backtest OU 2.5 salió negativo, lo cual es útil: el sistema ahora mide la realidad en
vez de ocultarla.
