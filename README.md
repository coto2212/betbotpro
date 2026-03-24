# BetBotPro v4.0.0 Market Engine

Base limpia de refactor para continuar BetBotPro desde `v3_12_3_empty_window_safe`.

## Qué incluye ya
- estructura v4 separada por dominios
- `market registry` central
- `targets` explícitos por mercado/línea
- `market_state` preparado para validación out-of-sample
- `pipeline_train.py`, `pipeline_backtest.py`, `pipeline_live.py`
- comando `doctor`
- comando `market-status`
- manifiestos y directorios de artifacts
- dataset histórico legado copiado a `data/historical.csv`
- `.env` copiado para arrancar rápido

## Qué NO está terminado todavía
Esta base **no es la v4 final completa**. Es una base seria y ordenada para construirla bien.
Todavía falta implementar la lógica completa de:
- captura Betfair modular
- scoring live final
- validación walk-forward por mercado
- calibración avanzada
- modelo final 1X2 / DNB

## Flujo recomendado
1. `python -m pip install -r requirements.txt`
2. `python -m pip install -e .`
3. `python -m betbotpro.cli doctor`
4. implementar `markets/registry.py` y `markets/targets.py` si cambias mercados
5. implementar `data/betfair_*` modular
6. implementar `validation/market_evaluator.py`
7. conectar `pipeline_train.py`
8. conectar `pipeline_live.py`

## Comandos disponibles
- `python -m betbotpro.cli doctor`
- `python -m betbotpro.cli market-status`
- `python -m betbotpro.cli build-historical`
- `python -m betbotpro.cli train`
- `python -m betbotpro.cli backtest`
- `python -m betbotpro.cli fetch-live`
- `python -m betbotpro.cli score-live`
- `python -m betbotpro.cli run-live`

## Documento clave
Lee `MIGRATION_PLAN.md` antes de tocar código.
# BetBotPro v4.7.1 - código completo, estructura y funcionamiento

Este archivo reúne la estructura del proyecto y el contenido de los archivos principales de código y documentación, listo para copiar y pegar.

Se han omitido por seguridad o tamaño: `.env`, `data/historical.csv`, `__pycache__`, `*.pyc`, `*.egg-info`.

## Estructura del proyecto

```text
betbotpro_v4_7_under25_leagues
├── artifacts
│   ├── calibration
│   │   ├── calibrators.json
│   │   └── manifest.json
│   ├── market_state
│   │   ├── market_state.csv
│   │   └── market_state.json
│   ├── models
│   │   ├── corners_model.json
│   │   ├── goals_poisson.json
│   │   ├── manifest.json
│   │   └── match_odds_model.json
│   ├── reports
│   │   └── backtest_report.md
│   └── validation
│       ├── backtest_market_metrics.csv
│       ├── market_metrics.csv
│       ├── market_metrics.json
│       ├── registry_snapshot.csv
│       ├── simulated_picks.csv
│       └── validation_report.md
├── artifacts_progress_test
│   ├── calibration
│   ├── logs
│   │   └── train.log
│   ├── market_state
│   ├── models
│   └── validation
│       └── registry_snapshot.csv
├── artifacts_quant
│   ├── calibration
│   ├── market_state
│   ├── models
│   └── validation
│       └── registry_snapshot.csv
├── artifacts_quant2
│   ├── calibration
│   ├── market_state
│   ├── models
│   └── validation
│       └── registry_snapshot.csv
├── artifacts_quant3
│   ├── calibration
│   ├── market_state
│   ├── models
│   └── validation
│       └── registry_snapshot.csv
├── artifacts_quant_v43
│   ├── calibration
│   ├── logs
│   │   └── train.log
│   ├── market_state
│   ├── models
│   └── validation
│       └── registry_snapshot.csv
├── artifacts_quant_v43b
│   ├── calibration
│   ├── logs
│   │   └── train.log
│   ├── market_state
│   ├── models
│   └── validation
│       └── registry_snapshot.csv
├── artifacts_v41
│   ├── calibration
│   │   ├── calibrators.json
│   │   └── manifest.json
│   ├── market_state
│   │   ├── market_state.csv
│   │   └── market_state.json
│   ├── models
│   │   ├── corners_model.json
│   │   ├── goals_poisson.json
│   │   ├── manifest.json
│   │   └── match_odds_model.json
│   ├── reports
│   │   └── backtest_report.md
│   └── validation
│       ├── backtest_market_metrics.csv
│       ├── market_metrics.csv
│       ├── market_metrics.json
│       ├── registry_snapshot.csv
│       ├── simulated_picks.csv
│       └── validation_report.md
├── artifacts_v47_test
│   ├── calibration
│   ├── logs
│   │   └── train.log
│   ├── market_state
│   ├── models
│   └── validation
│       └── registry_snapshot.csv
├── data
│   ├── cache
│   │   └── football_data
│   ├── live
│   │   ├── availability_snapshot.csv
│   │   ├── candidates.csv
│   │   ├── catalogue_snapshot.csv
│   │   ├── fixture_odds_snapshot.csv
│   │   ├── live_market_view.csv
│   │   ├── odds_snapshot.csv
│   │   └── picks.csv
│   └── processed
├── src
│   └── betbotpro
│       ├── data
│       │   ├── __init__.py
│       │   ├── betfair_auth.py
│       │   ├── betfair_books.py
│       │   ├── betfair_catalogue.py
│       │   ├── betfair_exchange.py
│       │   ├── betfair_normalize.py
│       │   ├── competition_mapper.py
│       │   ├── fixtures_repository.py
│       │   └── football_data.py
│       ├── domain
│       │   ├── __init__.py
│       │   ├── contracts.py
│       │   ├── entities.py
│       │   └── enums.py
│       ├── features
│       │   ├── __init__.py
│       │   ├── builder.py
│       │   ├── feature_schema.py
│       │   ├── live_builder.py
│       │   └── transforms.py
│       ├── live
│       │   ├── __init__.py
│       │   ├── explainer.py
│       │   ├── filters.py
│       │   ├── scorer.py
│       │   └── selector_input.py
│       ├── markets
│       │   ├── __init__.py
│       │   ├── availability.py
│       │   ├── catalog_map.py
│       │   ├── definitions.py
│       │   ├── registry.py
│       │   └── targets.py
│       ├── models
│       │   ├── __init__.py
│       │   ├── base.py
│       │   ├── calibrators.py
│       │   ├── corners_ml.py
│       │   ├── goals_poisson.py
│       │   ├── match_odds_model.py
│       │   └── model_store.py
│       ├── strategy
│       │   ├── __init__.py
│       │   ├── market_state.py
│       │   ├── parlay.py
│       │   ├── risk.py
│       │   ├── selector.py
│       │   └── value.py
│       ├── utils
│       │   ├── __init__.py
│       │   ├── frames.py
│       │   ├── io.py
│       │   ├── logging.py
│       │   ├── notify.py
│       │   ├── progress.py
│       │   └── time.py
│       ├── validation
│       │   ├── __init__.py
│       │   ├── market_evaluator.py
│       │   ├── market_state_builder.py
│       │   ├── metrics.py
│       │   ├── thresholds.py
│       │   └── walkforward.py
│       ├── __init__.py
│       ├── autotune.py
│       ├── cli.py
│       ├── config.py
│       ├── pipeline.py
│       ├── pipeline_backtest.py
│       ├── pipeline_live.py
│       └── pipeline_train.py
├── tests
│   ├── conftest.py
│   ├── test_betfair_mapping.py
│   ├── test_betfair_snapshot.py
│   ├── test_calibrators.py
│   ├── test_live_scoring.py
│   ├── test_market_state.py
│   ├── test_match_odds_model.py
│   ├── test_notify_format.py
│   ├── test_registry.py
│   ├── test_risk.py
│   ├── test_selector.py
│   ├── test_targets.py
│   └── test_train_backtest_endtoend.py
├── tmp_out_small
│   ├── reports
│   │   └── autotune_report.md
│   └── validation
│       ├── autotune_predictions.csv
│       ├── best_policy.json
│       ├── best_policy_picks.csv
│       ├── market_metrics.csv
│       └── policy_leaderboard.csv
├── .env.example
├── IMPLEMENTATION_CHECKLIST.md
├── MEJORAS_CUANTITATIVAS_V42.md
├── MEJORAS_CUANTITATIVAS_V43.md
├── MEJORAS_CUANTITATIVAS_V44.md
├── MEJORAS_CUANTITATIVAS_V45.md
├── MEJORAS_CUANTITATIVAS_V46.md
├── MEJORAS_CUANTITATIVAS_V47.md
├── MEJORAS_CUANTITATIVAS_V471_LIVE_FLEX.md
├── MEJORAS_V41.md
├── MEJORAS_V422_PROGRESS.md
├── MIGRATION_PLAN.md
├── pd.DataFrame
├── pyproject.toml
├── README.md
├── requirements.txt
├── run_backtest.bat
├── run_fetch_live.bat
├── run_live.bat
├── run_score_live.bat
├── run_train.bat
└── UPDATED_NOTES.md
```

## Funcionamiento resumido

- `train`: lee el histórico, genera features, ejecuta walk-forward/autotune, elige la mejor policy y escribe artefactos.
- `fetch-live`: descarga catálogo y cuotas live de Betfair.
- `score-live`: combina market state + snapshots + policy para generar candidatos y picks live.
- `backtest`: simula picks sobre histórico con la lógica del bot.

## Archivos incluidos

- `.env.example`
- `IMPLEMENTATION_CHECKLIST.md`
- `MEJORAS_CUANTITATIVAS_V42.md`
- `MEJORAS_CUANTITATIVAS_V43.md`
- `MEJORAS_CUANTITATIVAS_V44.md`
- `MEJORAS_CUANTITATIVAS_V45.md`
- `MEJORAS_CUANTITATIVAS_V46.md`
- `MEJORAS_CUANTITATIVAS_V47.md`
- `MEJORAS_CUANTITATIVAS_V471_LIVE_FLEX.md`
- `MEJORAS_V41.md`
- `MEJORAS_V422_PROGRESS.md`
- `MIGRATION_PLAN.md`
- `README.md`
- `UPDATED_NOTES.md`
- `pyproject.toml`
- `requirements.txt`
- `run_backtest.bat`
- `run_fetch_live.bat`
- `run_live.bat`
- `run_score_live.bat`
- `run_train.bat`
- `tests/conftest.py`
- `tests/test_betfair_mapping.py`
- `tests/test_betfair_snapshot.py`
- `tests/test_calibrators.py`
- `tests/test_live_scoring.py`
- `tests/test_market_state.py`
- `tests/test_match_odds_model.py`
- `tests/test_notify_format.py`
- `tests/test_registry.py`
- `tests/test_risk.py`
- `tests/test_selector.py`
- `tests/test_targets.py`
- `tests/test_train_backtest_endtoend.py`
- `artifacts/reports/backtest_report.md`
- `artifacts/validation/validation_report.md`
- `artifacts_v41/reports/backtest_report.md`
- `artifacts_v41/validation/validation_report.md`
- `src/betbotpro/__init__.py`
- `src/betbotpro/autotune.py`
- `src/betbotpro/cli.py`
- `src/betbotpro/config.py`
- `src/betbotpro/pipeline.py`
- `src/betbotpro/pipeline_backtest.py`
- `src/betbotpro/pipeline_live.py`
- `src/betbotpro/pipeline_train.py`
- `tmp_out_small/reports/autotune_report.md`
- `src/betbotpro/data/__init__.py`
- `src/betbotpro/data/betfair_auth.py`
- `src/betbotpro/data/betfair_books.py`
- `src/betbotpro/data/betfair_catalogue.py`
- `src/betbotpro/data/betfair_exchange.py`
- `src/betbotpro/data/betfair_normalize.py`
- `src/betbotpro/data/competition_mapper.py`
- `src/betbotpro/data/fixtures_repository.py`
- `src/betbotpro/data/football_data.py`
- `src/betbotpro/domain/__init__.py`
- `src/betbotpro/domain/contracts.py`
- `src/betbotpro/domain/entities.py`
- `src/betbotpro/domain/enums.py`
- `src/betbotpro/features/__init__.py`
- `src/betbotpro/features/builder.py`
- `src/betbotpro/features/feature_schema.py`
- `src/betbotpro/features/live_builder.py`
- `src/betbotpro/features/transforms.py`
- `src/betbotpro/live/__init__.py`
- `src/betbotpro/live/explainer.py`
- `src/betbotpro/live/filters.py`
- `src/betbotpro/live/scorer.py`
- `src/betbotpro/live/selector_input.py`
- `src/betbotpro/markets/__init__.py`
- `src/betbotpro/markets/availability.py`
- `src/betbotpro/markets/catalog_map.py`
- `src/betbotpro/markets/definitions.py`
- `src/betbotpro/markets/registry.py`
- `src/betbotpro/markets/targets.py`
- `src/betbotpro/models/__init__.py`
- `src/betbotpro/models/base.py`
- `src/betbotpro/models/calibrators.py`
- `src/betbotpro/models/corners_ml.py`
- `src/betbotpro/models/goals_poisson.py`
- `src/betbotpro/models/match_odds_model.py`
- `src/betbotpro/models/model_store.py`
- `src/betbotpro/strategy/__init__.py`
- `src/betbotpro/strategy/market_state.py`
- `src/betbotpro/strategy/parlay.py`
- `src/betbotpro/strategy/risk.py`
- `src/betbotpro/strategy/selector.py`
- `src/betbotpro/strategy/value.py`
- `src/betbotpro/utils/__init__.py`
- `src/betbotpro/utils/frames.py`
- `src/betbotpro/utils/io.py`
- `src/betbotpro/utils/logging.py`
- `src/betbotpro/utils/notify.py`
- `src/betbotpro/utils/progress.py`
- `src/betbotpro/utils/time.py`
- `src/betbotpro/validation/__init__.py`
- `src/betbotpro/validation/market_evaluator.py`
- `src/betbotpro/validation/market_state_builder.py`
- `src/betbotpro/validation/metrics.py`
- `src/betbotpro/validation/thresholds.py`
- `src/betbotpro/validation/walkforward.py`


---

## Archivo: `.env.example`

```
# Optional
TELEGRAM_BOT_TOKEN=
TELEGRAM_CHAT_ID=

# Betfair (needed for fetch-fixtures / score-live)
BETFAIR_LOGIN_MODE=interactive
BETFAIR_APP_KEY=
BETFAIR_USERNAME=
BETFAIR_PASSWORD=
BETFAIR_CERT_FILE=
BETFAIR_KEY_FILE=
BETFAIR_JURISDICTION=es

```

---

## Archivo: `IMPLEMENTATION_CHECKLIST.md`

```
# Implementation checklist

## Arquitectura
- [ ] Confirmar mercados iniciales v4
- [ ] Confirmar líneas goals
- [ ] Confirmar líneas corners
- [ ] Confirmar estados finales de mercado

## Data / Betfair
- [ ] `betfair_auth.py`
- [ ] `betfair_catalogue.py`
- [ ] `betfair_books.py`
- [ ] `competition_mapper.py`
- [ ] `betfair_normalize.py`
- [ ] `fixtures_repository.py`

## Market engine
- [ ] `markets/definitions.py`
- [ ] `markets/registry.py`
- [ ] `markets/targets.py`
- [ ] `markets/availability.py`

## Validation
- [ ] `validation/walkforward.py`
- [ ] `validation/metrics.py`
- [ ] `validation/thresholds.py`
- [ ] `validation/market_evaluator.py`
- [ ] `validation/market_state_builder.py`

## Live
- [ ] `live/scorer.py`
- [ ] `live/filters.py`
- [ ] `live/explainer.py`

## Strategy
- [ ] `strategy/selector.py`
- [ ] `strategy/risk.py`
- [ ] `strategy/market_state.py`

## Notify
- [ ] mensaje por pick
- [ ] resumen de ejecución
- [ ] empty-run útil

```

---

## Archivo: `MEJORAS_CUANTITATIVAS_V42.md`

```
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

```

---

## Archivo: `MEJORAS_CUANTITATIVAS_V43.md`

```
# BetBotPro v4.3 cuantitativo agresivo

Mejoras principales:
- Corrige la lectura de cuotas históricas dentro del autotune.
- El search de policies ya no se queda en 0 picks por un fallo de merge interno.
- Añade `fixture_key` y evita picks duplicados del mismo partido en la policy search.
- Amplía el grid de búsqueda de policies para encontrar configuraciones que sí produzcan picks reales.
- Exporta `best_policy_picks.csv` con las apuestas históricas seleccionadas por la policy ganadora.
- Propaga `policy_min_market_roi` al selector live para bloquear mercados históricamente flojos.

Comando recomendado:

```bash
set PYTHONPATH=src
py -m betbotpro.cli train --historical data/historical.csv --out-dir artifacts_quant
```

```

---

## Archivo: `MEJORAS_CUANTITATIVAS_V44.md`

```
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

```

---

## Archivo: `MEJORAS_CUANTITATIVAS_V45.md`

```
# BetBotPro v4.5

## Cambios principales
- desempate inteligente entre policies equivalentes
- leaderboard compacto (`policy_unique_leaderboard.csv`) para quitar duplicados con mismo resultado
- diagnóstico de la policy ganadora (`policy_diagnostics.json` y `policy_diagnostics.md`)
- breakdown de picks de la policy ganadora por mercado y por tramo de cuota
- más métricas en policy search: cobertura por ventanas, número de mercados, odds medias, probabilidad media

## Nuevos archivos esperados tras `train`
- `validation/policy_unique_leaderboard.csv`
- `validation/policy_diagnostics.json`
- `reports/policy_diagnostics.md`
- `validation/best_policy_breakdown_by_market.csv`
- `validation/best_policy_breakdown_by_odds.csv`

## Para qué sirve
Esta versión no solo busca una policy, también explica:
- por qué gana la mejor
- cuántas filas sobreviven a cada filtro
- en qué mercados gana o pierde
- en qué tramos de cuota gana o pierde

Así, cuando me pases resultados, podré decirte con mucha más precisión qué falla y qué conviene mejorar.

```

---

## Archivo: `MEJORAS_CUANTITATIVAS_V46.md`

```
# BetBotPro v4.6

- Holdout temporal reservado para elegir policy con menos sobreajuste.
- Policies con `market_scope` separado para `over 2.5` y `under 2.5`.
- Soporte de `min_odds` además de `max_odds`.
- Breakdown nuevo por liga: `best_policy_breakdown_by_league.csv`.
- Selector live alineado con `policy_min_odds` y `policy_market_scope`.

```

---

## Archivo: `MEJORAS_CUANTITATIVAS_V47.md`

```
# BetBotPro v4.7

- enfoque prioritario en Under 2.5
- holdout temporal más duro (33% final + chequeo de las 2 últimas ventanas)
- búsqueda automática de filtro por ligas rentables
- policy final exporta allowed_leagues y league_filter_mode
- selector live respeta policy_market_scope y policy_allowed_leagues

```

---

## Archivo: `MEJORAS_CUANTITATIVAS_V471_LIVE_FLEX.md`

```
# BetBotPro v4.7.1 live-flex

Cambios principales:
- mantiene el enfoque de v4.7 en Under 2.5 y ligas filtradas
- si el filtro live estricto deja 0 candidatos, aplica un fallback flexible
- el fallback solo afloja edge/EV/model_prob/calibración; mantiene mercado, ligas y rango de cuotas
- añade columna `selection_mode` en picks/candidates seleccionados (`strict` o `live_flex`)

Objetivo:
- evitar días completamente secos cuando la policy buena es demasiado estrecha para el snapshot live
- seguir priorizando picks consistentes con la policy entrenada

```

---

## Archivo: `MEJORAS_V41.md`

```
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

```

---

## Archivo: `MEJORAS_V422_PROGRESS.md`

```
# BetBotPro v4.2.2 — progreso y logs

Esta versión añade visibilidad real al comando `train`:

- progreso por fases (`1/6`, `2/6`, etc.)
- progreso de ventanas walk-forward con ETA aproximada
- progreso de búsqueda de policies
- log persistente en `artifacts.../logs/train.log`
- compatibilidad con el hotfix de `tabulate`

## Ejecución recomendada

```bat
cd C:\Users\aleco\Documents\Bet\betbotpro_v4_2_2_cuantitativo_progress
set PYTHONPATH=src
py -m betbotpro.cli train --historical data/historical.csv --out-dir artifacts_quant
```

## Log generado

Cuando termine o mientras corre:

```bat
type artifacts_quant\logs\train.log
```

```

---

## Archivo: `MIGRATION_PLAN.md`

```
# Migration plan: v3_12_3 -> v4_0_0_market_engine

## Objetivo
Pasar de una base monolítica con demasiada lógica en `pipeline.py` y `data/betfair_exchange.py`
a una base centrada en:
- registry
- targets
- validation
- market_state
- live execution

## Qué se conserva conceptualmente
- `config.py`
- `features/builder.py`
- `strategy/value.py`
- `strategy/risk.py`
- `utils/notify.py`
- `models/goals_poisson.py` como motor estructural
- `models/corners_ml.py`
- protección empty-window-safe

## Qué se refactoriza sí o sí
- `data/betfair_exchange.py` -> partir en auth/catalogue/books/normalize/mapper/repository
- `pipeline.py` -> partir en train/backtest/live
- `goals_poisson.py` -> separar parte estructural y calibración/salidas 1X2-DNB
- `market_state.py` -> pasar a depender de validación real

## Fases recomendadas
### Fase 1
- cerrar `markets/registry.py`
- cerrar `markets/targets.py`
- cerrar `domain/entities.py`
- definir schemas en `domain/contracts.py`

### Fase 2
- extraer Betfair modular
- montar snapshots `fixtures_snapshot.csv`, `odds_snapshot.csv`, `availability_snapshot.csv`

### Fase 3
- montar `validation/market_evaluator.py`
- montar `validation/market_state_builder.py`
- generar `artifacts/market_state/market_state.csv`

### Fase 4
- rehacer `models/goals_poisson.py`
- crear `models/match_odds_model.py`
- crear `models/calibrators.py`

### Fase 5
- conectar `live/scorer.py`
- conectar `strategy/selector.py`
- conectar `strategy/risk.py`
- mejorar `utils/notify.py`

```

---

## Archivo: `README.md`

```
# BetBotPro v4.0.0 Market Engine

Base limpia de refactor para continuar BetBotPro desde `v3_12_3_empty_window_safe`.

## Qué incluye ya
- estructura v4 separada por dominios
- `market registry` central
- `targets` explícitos por mercado/línea
- `market_state` preparado para validación out-of-sample
- `pipeline_train.py`, `pipeline_backtest.py`, `pipeline_live.py`
- comando `doctor`
- comando `market-status`
- manifiestos y directorios de artifacts
- dataset histórico legado copiado a `data/historical.csv`
- `.env` copiado para arrancar rápido

## Qué NO está terminado todavía
Esta base **no es la v4 final completa**. Es una base seria y ordenada para construirla bien.
Todavía falta implementar la lógica completa de:
- captura Betfair modular
- scoring live final
- validación walk-forward por mercado
- calibración avanzada
- modelo final 1X2 / DNB

## Flujo recomendado
1. `python -m pip install -r requirements.txt`
2. `python -m pip install -e .`
3. `python -m betbotpro.cli doctor`
4. implementar `markets/registry.py` y `markets/targets.py` si cambias mercados
5. implementar `data/betfair_*` modular
6. implementar `validation/market_evaluator.py`
7. conectar `pipeline_train.py`
8. conectar `pipeline_live.py`

## Comandos disponibles
- `python -m betbotpro.cli doctor`
- `python -m betbotpro.cli market-status`
- `python -m betbotpro.cli build-historical`
- `python -m betbotpro.cli train`
- `python -m betbotpro.cli backtest`
- `python -m betbotpro.cli fetch-live`
- `python -m betbotpro.cli score-live`
- `python -m betbotpro.cli run-live`

## Documento clave
Lee `MIGRATION_PLAN.md` antes de tocar código.

```

---

## Archivo: `UPDATED_NOTES.md`

```
Esta versión incluye:
- targets y evaluación heurística inicial v4
- walk-forward básico
- market_state con quality_status y operational_status
- live availability por catálogo de Betfair
- scoring de candidatos live con odds_snapshot.csv

Comandos rápidos:
python -m pip install -e .
python -m betbotpro.cli train
python -m betbotpro.cli market-status
python -c "from pathlib import Path; from betbotpro.pipeline_live import run_live; print(run_live(Path('artifacts'), Path('data/live/catalogue_snapshot.csv'), Path('data/live/odds_snapshot.csv')))"

```

---

## Archivo: `pyproject.toml`

```
[build-system]
requires = ["setuptools>=68", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "betbotpro"
version = "4.0.0"
description = "BetBotPro v4 multi-market engine scaffold"
readme = "README.md"
requires-python = ">=3.11"
dependencies = [
  "pandas>=2.2",
  "numpy>=1.26",
  "scikit-learn>=1.5",
  "scipy>=1.13",
  "requests>=2.32",
  "python-dotenv>=1.0",
  "typer>=0.12",
  "pydantic>=2.8",
  "pydantic-settings>=2.4",
  "joblib>=1.4",
  "rich>=13.7",
]

[tool.setuptools]
package-dir = {"" = "src"}

[tool.setuptools.packages.find]
where = ["src"]

```

---

## Archivo: `requirements.txt`

```
pandas>=2.2
numpy>=1.26
scikit-learn>=1.5
scipy>=1.13
requests>=2.32
python-dotenv>=1.0
typer>=0.12
pydantic>=2.8
pydantic-settings>=2.4
joblib>=1.4
rich>=13.7

```

---

## Archivo: `run_backtest.bat`

```
run_backtest
python -m betbotpro.cli backtest

```

---

## Archivo: `run_fetch_live.bat`

```
run_fetch_live
python -m betbotpro.cli fetch-live

```

---

## Archivo: `run_live.bat`

```
run_live
python -m betbotpro.cli run-live

```

---

## Archivo: `run_score_live.bat`

```
run_score_live
python -m betbotpro.cli score-live

```

---

## Archivo: `run_train.bat`

```
run_train
python -m betbotpro.cli train

```

---

## Archivo: `tests/conftest.py`

```python
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

```

---

## Archivo: `tests/test_betfair_mapping.py`

```python
def test_placeholder():
    assert True

```

---

## Archivo: `tests/test_betfair_snapshot.py`

```python
def test_placeholder():
    assert True

```

---

## Archivo: `tests/test_calibrators.py`

```python
import pandas as pd

from betbotpro.models.calibrators import fit_market_calibrators, calibrate_market_probability


def test_fit_calibrators_and_apply():
    df = pd.read_csv("data/historical.csv").head(600)
    cals = fit_market_calibrators(df, method="sigmoid")
    p = calibrate_market_probability(0.55, "goals_ou_over_2_5", cals)
    assert 0.0 < p < 1.0

```

---

## Archivo: `tests/test_live_scoring.py`

```python
def test_placeholder():
    assert True

```

---

## Archivo: `tests/test_market_state.py`

```python
from pathlib import Path

from betbotpro.strategy.market_state import market_state_path


def test_market_state_path():
    assert str(market_state_path("artifacts")).endswith("artifacts/market_state/market_state.csv")

```

---

## Archivo: `tests/test_match_odds_model.py`

```python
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

```

---

## Archivo: `tests/test_notify_format.py`

```python
from betbotpro.utils.notify import format_pick_message


def test_notify_format():
    text = format_pick_message({"home_team": "A", "away_team": "B", "market_id": "goals_ou_over_2_5"})
    assert "A vs B" in text

```

---

## Archivo: `tests/test_registry.py`

```python
from betbotpro.markets.registry import build_market_registry


def test_registry_has_unique_market_ids():
    registry = build_market_registry()
    ids = [row["market_id"] for row in registry]
    assert len(ids) == len(set(ids))

```

---

## Archivo: `tests/test_risk.py`

```python
from betbotpro.strategy.risk import cap_stake


def test_cap_stake_positive():
    assert cap_stake(250) > 0

```

---

## Archivo: `tests/test_selector.py`

```python
import pandas as pd

from betbotpro.strategy.selector import select_top_candidates


def test_selector_limit():
    df = pd.DataFrame({"selection_score": [1, 2, 3]})
    assert len(select_top_candidates(df, limit=2)) == 2

```

---

## Archivo: `tests/test_targets.py`

```python
import pandas as pd

from betbotpro.markets.targets import target_goals_over


def test_target_goals_over():
    df = pd.DataFrame({"FTHG": [2], "FTAG": [1]})
    assert int(target_goals_over(df, 2.5).iloc[0]) == 1

```

---

## Archivo: `tests/test_train_backtest_endtoend.py`

```python
from pathlib import Path

from betbotpro.pipeline_backtest import run_backtest
from betbotpro.pipeline_train import run_train


def test_train_and_backtest_end_to_end(tmp_path: Path):
    train = run_train(Path("data/historical.csv"), tmp_path / "artifacts")
    backtest = run_backtest(Path("data/historical.csv"), tmp_path / "artifacts")
    assert Path(train["goals_model_json"]).exists()
    assert Path(train["match_odds_model_json"]).exists()
    assert Path(train["calibrators_json"]).exists()
    assert Path(backtest["backtest_report_md"]).exists()

```

---

## Archivo: `artifacts/reports/backtest_report.md`

```
# Backtest report v4.1

- ventanas walk-forward: 8
- picks simulados: 2648
- stake total: 6620.00
- profit total: -274.97
- ROI total: -0.0415
- hit rate: 0.5804

## Resumen por mercado

| market_id          |   picks |   wins |   profit |   stake |   hit_rate |        roi |
|:-------------------|--------:|-------:|---------:|--------:|-----------:|-----------:|
| goals_ou_over_2_5  |    2641 |   1534 | -270.75  |  6602.5 |   0.580841 | -0.0410072 |
| goals_ou_under_2_5 |       7 |      3 |   -4.225 |    17.5 |   0.428571 | -0.241429  |
```

---

## Archivo: `artifacts/validation/validation_report.md`

```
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
```

---

## Archivo: `artifacts_v41/reports/backtest_report.md`

```
# Backtest report v4.1

- ventanas walk-forward: 8
- picks simulados: 2648
- stake total: 6620.00
- profit total: -274.97
- ROI total: -0.0415
- hit rate: 0.5804

## Resumen por mercado

| market_id          |   picks |   wins |   profit |   stake |   hit_rate |        roi |
|:-------------------|--------:|-------:|---------:|--------:|-----------:|-----------:|
| goals_ou_over_2_5  |    2641 |   1534 | -270.75  |  6602.5 |   0.580841 | -0.0410072 |
| goals_ou_under_2_5 |       7 |      3 |   -4.225 |    17.5 |   0.428571 | -0.241429  |
```

---

## Archivo: `artifacts_v41/validation/validation_report.md`

```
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
```

---

## Archivo: `src/betbotpro/__init__.py`

```python
__all__ = ['__version__']
__version__ = '4.0.0'

```

---

## Archivo: `src/betbotpro/autotune.py`

```python
from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable

import numpy as np
import pandas as pd


def _df_to_table(df: pd.DataFrame) -> str:
    try:
        return df.to_markdown(index=False)
    except Exception:
        if df.empty:
            return "(sin datos)"
        return df.to_csv(index=False)

from betbotpro.markets.registry import build_market_registry
from betbotpro.markets.targets import build_target_for_market_row
from betbotpro.models.calibrators import (
    _fit_isotonic,
    _fit_sigmoid,
    apply_calibration,
)
from betbotpro.models.corners_ml import fit_corners_model, predict_corners_total_mean
from betbotpro.models.goals_poisson import fit_goals_poisson_model, predict_fixture_distribution
from betbotpro.models.match_odds_model import fit_match_odds_model, predict_match_odds_probabilities
from betbotpro.validation.metrics import summarize_binary_metrics
from betbotpro.validation.walkforward import build_walkforward_windows, split_window


@dataclass(frozen=True)
class GoalsVariant:
    name: str
    prior_weight: float
    home_advantage: float
    total_goals_scale: float


GOALS_VARIANTS: tuple[GoalsVariant, ...] = (
    GoalsVariant("balanced", prior_weight=8.0, home_advantage=1.00, total_goals_scale=1.00),
    GoalsVariant("defensive", prior_weight=12.0, home_advantage=0.98, total_goals_scale=0.95),
    GoalsVariant("aggressive", prior_weight=6.0, home_advantage=1.03, total_goals_scale=1.06),
)

CALIBRATION_METHODS: tuple[str, ...] = ("identity", "sigmoid", "isotonic")


def _build_policy_grid() -> tuple[dict, ...]:
    rows: list[dict] = []
    market_scopes = ("goals_ou_under_2_5", "all", "goals_ou_over_2_5")
    for market_scope in market_scopes:
        for min_edge in (0.000, 0.005, 0.010, 0.015, 0.020):
            for min_ev in (0.000, 0.005, 0.010, 0.015, 0.020):
                for min_model_prob in (0.42, 0.46, 0.50, 0.54, 0.58):
                    for min_odds in (1.35, 1.55, 1.70):
                        for max_odds in (2.20, 2.60, 2.80, 3.20):
                            if min_odds >= max_odds:
                                continue
                            for min_market_roi in (-0.05, -0.03, 0.00, 0.03):
                                for max_picks_per_window in (20, 12, 8, 6):
                                    rows.append({
                                        "name": f"{market_scope}_e{min_edge:+.3f}_v{min_ev:+.3f}_p{min_model_prob:.2f}_o{min_odds:.2f}-{max_odds:.1f}_mr{min_market_roi:+.2f}_w{max_picks_per_window}",
                                        "market_scope": market_scope,
                                        "min_edge": float(min_edge),
                                        "min_ev": float(min_ev),
                                        "min_model_prob": float(min_model_prob),
                                        "min_odds": float(min_odds),
                                        "max_odds": float(max_odds),
                                        "min_market_roi": float(min_market_roi),
                                        "max_picks_per_window": max_picks_per_window,
                                    })
    rows.extend([
        {"name": "all_balanced_capture", "market_scope": "all", "min_edge": 0.000, "min_ev": 0.000, "min_model_prob": 0.42, "min_odds": 1.30, "max_odds": 3.40, "min_market_roi": -0.03, "max_picks_per_window": 20},
        {"name": "over25_sharp", "market_scope": "goals_ou_over_2_5", "min_edge": 0.010, "min_ev": 0.010, "min_model_prob": 0.44, "min_odds": 1.35, "max_odds": 3.40, "min_market_roi": -0.03, "max_picks_per_window": 12},
        {"name": "under25_sharp", "market_scope": "goals_ou_under_2_5", "min_edge": 0.010, "min_ev": 0.010, "min_model_prob": 0.44, "min_odds": 1.35, "max_odds": 3.40, "min_market_roi": -0.03, "max_picks_per_window": 12},
    ])
    deduped: dict[str, dict] = {}
    for row in rows:
        deduped[row["name"]] = row
    return tuple(deduped.values())


POLICY_GRID: tuple[dict, ...] = _build_policy_grid()


def _clip_probs(values: Iterable[float], eps: float = 1e-6) -> np.ndarray:
    arr = np.asarray(list(values), dtype=float)
    return np.clip(arr, eps, 1.0 - eps)


def _poisson_pmf(lmbda: float, k: int) -> float:
    return math.exp(-lmbda) * (lmbda ** k) / math.factorial(k)


def _poisson_over_prob(mean: float, line: float, max_total: int = 30) -> float:
    threshold = int(math.floor(float(line) + 1e-9))
    probs = np.array([_poisson_pmf(mean, i) for i in range(max_total + 1)], dtype=float)
    probs = probs / probs.sum()
    return float(probs[(threshold + 1) :].sum())


def _poisson_under_prob(mean: float, line: float, max_total: int = 30) -> float:
    threshold = int(math.floor(float(line) + 1e-9))
    probs = np.array([_poisson_pmf(mean, i) for i in range(max_total + 1)], dtype=float)
    probs = probs / probs.sum()
    return float(probs[:threshold].sum())


def _fit_goals_variant(historical_df: pd.DataFrame, variant: GoalsVariant) -> dict:
    model = fit_goals_poisson_model(historical_df, prior_weight=variant.prior_weight)
    model["variant_name"] = variant.name
    model["variant_params"] = {
        "prior_weight": variant.prior_weight,
        "home_advantage": variant.home_advantage,
        "total_goals_scale": variant.total_goals_scale,
    }
    return model


def _probability_for_market(
    market_row: pd.Series,
    goals_model: dict,
    match_odds_model: dict,
    corners_model: dict,
    row: pd.Series,
) -> float:
    market_id = str(market_row["market_id"])
    family = str(market_row["family"])
    selection_key = str(market_row["selection_key"])
    line = market_row.get("line", np.nan)

    if family in {"goals_ou", "btts"}:
        dist = predict_fixture_distribution(
            goals_model,
            league=str(row["league"]),
            home_team=str(row["home"]),
            away_team=str(row["away"]),
        )
        if family == "btts":
            return float(dist.get("btts_yes", 0.5))
        threshold = float(line)
        over_prob = float(dist.get(f"goals_ou_over_{str(threshold).replace('.', '_')}", np.nan))
        if np.isnan(over_prob):
            over_prob = 0.5
            mat = dist.get("matrix")
            if mat is not None:
                over_prob = float(sum(mat[i, j] for i in range(mat.shape[0]) for j in range(mat.shape[1]) if i + j > int(math.floor(threshold + 1e-9))))
        return float(over_prob if selection_key == "over" else 1.0 - over_prob)

    if family in {"match_odds", "draw_no_bet"}:
        probs = predict_match_odds_probabilities(
            match_odds_model,
            goals_model,
            league=str(row["league"]),
            home_team=str(row["home"]),
            away_team=str(row["away"]),
        )
        return float(probs.get(market_id, 0.5))

    if family == "corners_ou":
        mean_total = float(predict_corners_total_mean(corners_model, str(row["league"])))
        if selection_key == "over":
            return _poisson_over_prob(mean_total, float(line))
        return _poisson_under_prob(mean_total, float(line))

    return 0.5


def _odds_candidates_for_market(market_id: str) -> list[str]:
    mapping = {
        "goals_ou_over_2_5": ["Avg>2.5", "B365>2.5", "P>2.5"],
        "goals_ou_under_2_5": ["Avg<2.5", "B365<2.5", "P<2.5"],
    }
    return mapping.get(market_id, [])


def _pick_odds_value(row: pd.Series, market_id: str) -> float | None:
    for col in _odds_candidates_for_market(market_id):
        odds = pd.to_numeric(row.get(col), errors="coerce")
        if pd.notna(odds) and float(odds) > 1.01:
            return float(odds)
    return None


def _market_supports_profit_eval(market_id: str) -> bool:
    return len(_odds_candidates_for_market(market_id)) > 0


def _fixture_key_from_frame(df: pd.DataFrame) -> pd.Series:
    parts = [
        df.get("date", pd.Series("", index=df.index)).astype(str),
        df.get("league", pd.Series("", index=df.index)).astype(str),
        df.get("home", pd.Series("", index=df.index)).astype(str),
        df.get("away", pd.Series("", index=df.index)).astype(str),
    ]
    return parts[0] + "|" + parts[1] + "|" + parts[2] + "|" + parts[3]


def _objective_score(summary: dict) -> float:
    profit = float(summary.get("profit", 0.0))
    roi = float(summary.get("roi", 0.0))
    consistency = float(summary.get("positive_window_rate", 0.0))
    picks = float(summary.get("picks", 0.0))
    max_drawdown = abs(float(summary.get("max_drawdown", 0.0)))
    brier = float(summary.get("brier", 0.25))
    cal = float(summary.get("calibration_error", 0.10))
    sample_penalty = 0.0 if picks >= 40 else (40 - picks) * 0.01
    return (
        roi * 100.0
        + profit * 0.08
        + consistency * 12.0
        + max(min(picks, 120.0), 0.0) * 0.02
        - max_drawdown * 0.05
        - brier * 25.0
        - cal * 20.0
        - sample_penalty
    )


def _compute_drawdown(pnl: pd.Series) -> float:
    if pnl.empty:
        return 0.0
    equity = pnl.cumsum()
    running_max = equity.cummax()
    drawdown = equity - running_max
    return float(drawdown.min())


def _calibration_dict(method: str, y_true: np.ndarray, y_prob: np.ndarray) -> dict:
    if method == "identity":
        return {"kind": "identity", "method": method}
    if method == "sigmoid":
        cal = _fit_sigmoid(y_true, y_prob)
    else:
        cal = _fit_isotonic(y_true, y_prob)
    cal["method"] = method
    return cal


def _summarize_policy_predictions(predictions_df: pd.DataFrame) -> dict:
    if predictions_df.empty:
        return {
            "picks": 0,
            "wins": 0,
            "profit": 0.0,
            "stake": 0.0,
            "roi": 0.0,
            "hit_rate": 0.0,
            "max_drawdown": 0.0,
            "positive_window_rate": 0.0,
            "window_coverage": 0.0,
            "market_count": 0,
            "avg_odds": 0.0,
            "avg_model_prob": 0.0,
        }
    picks = int(len(predictions_df))
    wins = int(predictions_df["won"].sum())
    profit = float(predictions_df["profit"].sum())
    stake = float(predictions_df["stake"].sum())
    roi = profit / stake if stake > 0 else 0.0
    hit = wins / picks if picks else 0.0
    max_dd = _compute_drawdown(predictions_df["profit"])
    window_summary = predictions_df.groupby("window_id")["profit"].sum()
    total_windows = int(predictions_df["window_id"].nunique())
    positive_windows = int((window_summary > 0).sum()) if len(window_summary) else 0
    pos_rate = float(positive_windows / total_windows) if total_windows else 0.0
    return {
        "picks": picks,
        "wins": wins,
        "profit": profit,
        "stake": stake,
        "roi": roi,
        "hit_rate": hit,
        "max_drawdown": max_dd,
        "positive_window_rate": pos_rate,
        "window_coverage": float(total_windows),
        "market_count": int(predictions_df["market_id"].nunique()) if "market_id" in predictions_df.columns else 0,
        "avg_odds": float(predictions_df["odds"].mean()) if "odds" in predictions_df.columns else 0.0,
        "avg_model_prob": float(predictions_df["model_prob"].mean()) if "model_prob" in predictions_df.columns else 0.0,
    }


def _policy_pick_frame(scored_df: pd.DataFrame, policy: dict) -> pd.DataFrame:
    if scored_df.empty:
        return pd.DataFrame()
    df = scored_df.copy()
    market_scope = str(policy.get("market_scope", "all"))
    if market_scope != "all":
        df = df[df["market_id"] == market_scope].copy()
    min_odds = float(policy.get("min_odds", 1.01))
    df = df[(df["odds"] >= min_odds) & (df["odds"] <= float(policy["max_odds"]))].copy()
    df = df[(df["edge"] >= float(policy["min_edge"])) & (df["ev"] >= float(policy["min_ev"]))].copy()
    df = df[df["model_prob"] >= float(policy["min_model_prob"])].copy()
    if "market_roi" in df.columns and "min_market_roi" in policy:
        df = df[df["market_roi"].fillna(0.0) >= float(policy["min_market_roi"])].copy()
    if df.empty:
        return df
    df["selection_score"] = (
        (df["ev"] * 0.48)
        + (df["edge"] * 0.24)
        + (df["market_roi"] * 0.14)
        + (df["positive_window_rate"] * 0.08)
        + ((1.0 - df["brier"]) * 0.08)
        - (df["calibration_error"] * 0.08)
        + ((1.0 / df["odds"]) * 0.04)
    )
    df = df.sort_values(["window_id", "selection_score", "ev", "edge"], ascending=[True, False, False, False]).reset_index(drop=True)
    key_col = "fixture_key" if "fixture_key" in df.columns else None
    if key_col is not None:
        df = df.drop_duplicates(subset=["window_id", key_col], keep="first").reset_index(drop=True)
    cap = policy.get("max_picks_per_window")
    if cap is not None:
        df = (
            df.sort_values(["window_id", "selection_score", "ev", "edge"], ascending=[True, False, False, False])
            .groupby("window_id", group_keys=False)
            .head(int(cap))
            .reset_index(drop=True)
        )
    return df


def _policy_tiebreak_score(policy: dict, summary: dict) -> float:
    cap = policy.get("max_picks_per_window")
    cap_score = 0.0 if cap is None else max(0.0, (150.0 - float(cap)) * 0.01)
    market_scope = 0.12 if str(policy.get("market_scope", "all")) != "all" else 0.0
    return (
        float(policy.get("min_edge", 0.0)) * 8.0
        + float(policy.get("min_ev", 0.0)) * 8.0
        + float(policy.get("min_model_prob", 0.0)) * 1.8
        + float(policy.get("min_odds", 1.01)) * 0.08
        - float(policy.get("max_odds", 0.0)) * 0.04
        + float(policy.get("min_market_roi", 0.0)) * 0.6
        + cap_score
        + market_scope
        - abs(float(summary.get("max_drawdown", 0.0))) * 0.0005
    )


def _compact_policy_leaderboard(policy_df: pd.DataFrame) -> pd.DataFrame:
    if policy_df.empty:
        return policy_df.copy()
    compact = policy_df.sort_values(["objective_score", "roi", "profit", "picks", "tiebreak_score"], ascending=[False, False, False, False, False]).copy()
    compact["signature"] = compact.apply(lambda r: f"{int(r['picks'])}|{r['profit']:.4f}|{r['roi']:.6f}|{r['max_drawdown']:.4f}|{r['positive_window_rate']:.4f}", axis=1)
    compact = compact.drop_duplicates(subset=["signature"], keep="first").drop(columns=["signature"]).reset_index(drop=True)
    return compact


def _split_policy_train_holdout(policy_source_df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, list[int]]:
    if policy_source_df.empty or "window_id" not in policy_source_df.columns:
        return policy_source_df.copy(), pd.DataFrame(), []
    window_ids = sorted(int(v) for v in pd.Series(policy_source_df["window_id"]).dropna().unique().tolist())
    holdout_n = max(2, int(math.ceil(len(window_ids) * 0.33)))
    holdout_n = min(holdout_n, max(1, len(window_ids) - 1))
    holdout_windows = window_ids[-holdout_n:]
    holdout_df = policy_source_df[policy_source_df["window_id"].isin(holdout_windows)].copy()
    train_df = policy_source_df[~policy_source_df["window_id"].isin(holdout_windows)].copy()
    return train_df, holdout_df, holdout_windows


def _build_league_breakdown(best_policy_picks: pd.DataFrame) -> pd.DataFrame:
    if best_policy_picks.empty or "league" not in best_policy_picks.columns:
        return pd.DataFrame(columns=["league", "picks", "wins", "profit", "stake", "avg_odds", "avg_model_prob", "roi"])
    out = best_policy_picks.groupby(["league"], as_index=False).agg(
        picks=("league", "size"),
        wins=("won", "sum"),
        profit=("profit", "sum"),
        stake=("stake", "sum"),
        avg_odds=("odds", "mean"),
        avg_model_prob=("model_prob", "mean"),
    )
    out["roi"] = np.where(out["stake"] > 0, out["profit"] / out["stake"], 0.0)
    return out.sort_values(["profit", "roi", "picks"], ascending=[False, False, False]).reset_index(drop=True)


def _league_variant_candidates(train_picks: pd.DataFrame) -> list[dict]:
    base = [{"league_filter_mode": "all", "allowed_leagues": []}]
    if train_picks.empty or "league" not in train_picks.columns:
        return base
    league_df = _build_league_breakdown(train_picks)
    if league_df.empty:
        return base
    eligible = league_df[league_df["picks"] >= 4].copy()
    variants = list(base)
    if eligible.empty:
        return variants
    profitable = eligible[eligible["roi"] > 0].copy()
    strong = eligible[(eligible["roi"] >= 0.05) & (eligible["profit"] > 0)].copy()
    for name, frame in (("profitable", profitable), ("strong", strong)):
        leagues = frame["league"].astype(str).tolist()
        if leagues:
            variants.append({"league_filter_mode": name, "allowed_leagues": leagues})
    top_profit = eligible.sort_values(["profit", "roi", "picks"], ascending=[False, False, False]).head(5)
    if not top_profit.empty:
        variants.append({"league_filter_mode": "top_profit_5", "allowed_leagues": top_profit["league"].astype(str).tolist()})
    top_roi = eligible.sort_values(["roi", "profit", "picks"], ascending=[False, False, False]).head(4)
    if not top_roi.empty:
        variants.append({"league_filter_mode": "top_roi_4", "allowed_leagues": top_roi["league"].astype(str).tolist()})
    dedup = {}
    for item in variants:
        key = (item["league_filter_mode"], tuple(sorted(item["allowed_leagues"])))
        dedup[key] = item
    return list(dedup.values())


def _apply_league_filter(df: pd.DataFrame, allowed_leagues: list[str] | tuple[str, ...] | None) -> pd.DataFrame:
    if df.empty or not allowed_leagues or "league" not in df.columns:
        return df.copy()
    allowed = {str(x) for x in allowed_leagues if str(x)}
    if not allowed:
        return df.copy()
    return df[df["league"].astype(str).isin(allowed)].copy()


def _league_filter_tiebreak(allowed_leagues: list[str] | tuple[str, ...] | None) -> float:
    if not allowed_leagues:
        return 0.0
    return max(0.0, 0.3 - (len(list(allowed_leagues)) * 0.02))


def _diagnose_policy_behavior(policy_source_df: pd.DataFrame, best_policy: dict, best_policy_picks: pd.DataFrame, policy_df: pd.DataFrame, holdout_windows: list[int] | None = None) -> tuple[dict, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    diag: dict = {"best_policy": dict(best_policy)}
    stages = []
    df = policy_source_df.copy()
    stages.append({"stage": "base_profit_candidates", "rows": int(len(df))})
    if not df.empty:
        market_scope = str(best_policy.get("market_scope", "all"))
        if market_scope != "all":
            stages.append({"stage": "market_scope", "rows": int(len(df[df['market_id'] == market_scope]))})
            df = df[df["market_id"] == market_scope].copy()
        min_odds = float(best_policy.get("min_odds", 1.01))
        stages.append({"stage": "min_odds<=odds<=max_odds", "rows": int(len(df[(df['odds'] >= min_odds) & (df['odds'] <= float(best_policy['max_odds']))]))})
        df1 = df[(df["odds"] >= min_odds) & (df["odds"] <= float(best_policy["max_odds"]))].copy()
        stages.append({"stage": "edge>=min_edge", "rows": int(len(df1[df1['edge'] >= float(best_policy['min_edge'])]))})
        df2 = df1[df1["edge"] >= float(best_policy["min_edge"])].copy()
        stages.append({"stage": "ev>=min_ev", "rows": int(len(df2[df2['ev'] >= float(best_policy['min_ev'])]))})
        df3 = df2[df2["ev"] >= float(best_policy["min_ev"])].copy()
        stages.append({"stage": "model_prob>=min_model_prob", "rows": int(len(df3[df3['model_prob'] >= float(best_policy['min_model_prob'])]))})
        df4 = df3[df3["model_prob"] >= float(best_policy["min_model_prob"])].copy()
        if "market_roi" in df4.columns:
            stages.append({"stage": "market_roi>=min_market_roi", "rows": int(len(df4[df4['market_roi'] >= float(best_policy.get('min_market_roi', -1.0))]))})
    diag["filter_path"] = stages
    diag["leaderboard_rows"] = int(len(policy_df))
    nonzero = policy_df[policy_df["picks"] > 0].copy() if not policy_df.empty else pd.DataFrame()
    diag["nonzero_policy_rows"] = int(len(nonzero))
    if not nonzero.empty:
        diag["best_positive_profit_policies"] = nonzero[nonzero["profit"] > 0].shape[0]
        diag["median_nonzero_roi"] = float(nonzero["roi"].median())
        diag["median_nonzero_picks"] = float(nonzero["picks"].median())
    else:
        diag["best_positive_profit_policies"] = 0
        diag["median_nonzero_roi"] = 0.0
        diag["median_nonzero_picks"] = 0.0

    breakdown_market = pd.DataFrame()
    breakdown_odds = pd.DataFrame()
    breakdown_league = pd.DataFrame()
    if not best_policy_picks.empty:
        breakdown_market = best_policy_picks.groupby(["market_id"], as_index=False).agg(
            picks=("market_id", "size"),
            wins=("won", "sum"),
            profit=("profit", "sum"),
            stake=("stake", "sum"),
            avg_odds=("odds", "mean"),
            avg_model_prob=("model_prob", "mean"),
        )
        breakdown_market["roi"] = np.where(breakdown_market["stake"] > 0, breakdown_market["profit"] / breakdown_market["stake"], 0.0)
        breakdown_market = breakdown_market.sort_values(["profit", "roi", "picks"], ascending=[False, False, False]).reset_index(drop=True)

        bins = pd.cut(best_policy_picks["odds"], bins=[1.0, 1.4, 1.7, 2.1, 2.6, 3.2, 4.2, 6.0], include_lowest=True)
        breakdown_odds = best_policy_picks.assign(odds_bucket=bins.astype(str)).groupby("odds_bucket", as_index=False).agg(
            picks=("odds_bucket", "size"),
            wins=("won", "sum"),
            profit=("profit", "sum"),
            stake=("stake", "sum"),
            avg_odds=("odds", "mean"),
            avg_model_prob=("model_prob", "mean"),
        )
        breakdown_odds["roi"] = np.where(breakdown_odds["stake"] > 0, breakdown_odds["profit"] / breakdown_odds["stake"], 0.0)
        breakdown_odds = breakdown_odds.sort_values(["avg_odds"]).reset_index(drop=True)

        breakdown_league = _build_league_breakdown(best_policy_picks)
        holdout_mask = best_policy_picks["window_id"].isin(holdout_windows or []) if "window_id" in best_policy_picks.columns else pd.Series(False, index=best_policy_picks.index)
        holdout_df = best_policy_picks[holdout_mask].copy()
        train_df = best_policy_picks[~holdout_mask].copy()
        diag["best_policy_summary"] = {
            "picks": int(len(best_policy_picks)),
            "profit": float(best_policy_picks["profit"].sum()),
            "stake": float(best_policy_picks["stake"].sum()),
            "roi": float(best_policy_picks["profit"].sum() / best_policy_picks["stake"].sum()) if float(best_policy_picks["stake"].sum()) > 0 else 0.0,
            "markets": int(best_policy_picks["market_id"].nunique()),
            "avg_odds": float(best_policy_picks["odds"].mean()),
            "holdout_windows": list(holdout_windows or []),
            "train_picks": int(len(train_df)),
            "holdout_picks": int(len(holdout_df)),
            "holdout_profit": float(holdout_df["profit"].sum()) if not holdout_df.empty else 0.0,
            "holdout_roi": float(holdout_df["profit"].sum() / holdout_df["stake"].sum()) if not holdout_df.empty and float(holdout_df["stake"].sum()) > 0 else 0.0,
        }
    else:
        diag["best_policy_summary"] = {"picks": 0, "profit": 0.0, "stake": 0.0, "roi": 0.0, "markets": 0, "avg_odds": 0.0, "holdout_windows": list(holdout_windows or []), "train_picks": 0, "holdout_picks": 0, "holdout_profit": 0.0, "holdout_roi": 0.0}
    return diag, breakdown_market, breakdown_odds, breakdown_league


def run_autotune(
    historical_df: pd.DataFrame,
    out_dir: Path,
    progress: Callable[..., None] | None = None,
) -> dict:
    out_dir = Path(out_dir)
    registry = pd.DataFrame(build_market_registry())
    windows = build_walkforward_windows(historical_df)
    if not windows:
        raise ValueError("No hay suficientes datos para construir ventanas walk-forward")

    per_market_predictions: list[dict] = []

    if progress is not None:
        progress("walkforward_windows", current=0, total=len(windows), extra={"markets": len(registry)})

    for window_id, window in enumerate(windows, start=1):
        train_df, valid_df = split_window(historical_df, window)
        if train_df.empty or valid_df.empty:
            continue

        variant_models = {}
        variant_prediction_frames = {}
        if progress is not None:
            progress("window", current=window_id, total=len(windows), extra={"train_rows": len(train_df), "valid_rows": len(valid_df)})
        for variant in GOALS_VARIANTS:
            goals_model = _fit_goals_variant(train_df, variant)
            match_model = fit_match_odds_model(train_df, goals_model)
            corners_model = fit_corners_model(train_df)
            variant_models[variant.name] = (goals_model, match_model, corners_model)

            rows = []
            for _, row in valid_df.iterrows():
                dist = predict_fixture_distribution(
                    goals_model,
                    league=str(row["league"]),
                    home_team=str(row["home"]),
                    away_team=str(row["away"]),
                )
                match_probs = predict_match_odds_probabilities(
                    match_model,
                    goals_model,
                    league=str(row["league"]),
                    home_team=str(row["home"]),
                    away_team=str(row["away"]),
                )
                corners_mean = float(predict_corners_total_mean(corners_model, str(row["league"])))
                rows.append({
                    "date": row.get("date"),
                    "league": row.get("league"),
                    "home": row.get("home"),
                    "away": row.get("away"),
                    "fixture_key": f"{row.get('date')}|{row.get('league')}|{row.get('home')}|{row.get('away')}",
                    "dist": dist,
                    "match_probs": match_probs,
                    "corners_mean": corners_mean,
                    "raw_row": row.to_dict(),
                })
            variant_prediction_frames[variant.name] = pd.DataFrame(rows)

        for _, market_row in registry.iterrows():
            market_id = str(market_row["market_id"])
            y_true = []
            raw_predictions_by_variant = {variant.name: [] for variant in GOALS_VARIANTS}
            payload_rows = []

            for _, row in valid_df.iterrows():
                target_series = build_target_for_market_row(pd.DataFrame([row]), market_row)
                target = target_series.iloc[0] if hasattr(target_series, "iloc") else target_series
                if pd.isna(target):
                    continue
                target_int = int(target)
                y_true.append(target_int)

                row_payload = {"date": row.get("date"), "league": row.get("league"), "home": row.get("home"), "away": row.get("away")}
                for variant in GOALS_VARIANTS:
                    goals_model, match_model, corners_model = variant_models[variant.name]
                    prob = _probability_for_market(market_row, goals_model, match_model, corners_model, row)
                    prob = float(np.clip(prob, 1e-6, 1.0 - 1e-6))
                    raw_predictions_by_variant[variant.name].append(prob)
                    row_payload[f"prob_{variant.name}"] = prob
                row_payload["y_true"] = target_int
                row_payload["window_id"] = window_id
                row_payload["fixture_key"] = f"{row.get('date')}|{row.get('league')}|{row.get('home')}|{row.get('away')}"
                row_payload["source_row"] = row.to_dict()
                payload_rows.append(row_payload)

            if not y_true:
                continue

            y_true_arr = np.asarray(y_true, dtype=int)
            best_variant_name = "balanced"
            best_variant_prob = _clip_probs(raw_predictions_by_variant[best_variant_name])
            best_variant_brier = float(np.mean((best_variant_prob - y_true_arr) ** 2))
            for variant_name, probs in raw_predictions_by_variant.items():
                probs_arr = _clip_probs(probs)
                brier = float(np.mean((probs_arr - y_true_arr) ** 2))
                if brier < best_variant_brier:
                    best_variant_name = variant_name
                    best_variant_prob = probs_arr
                    best_variant_brier = brier

            base_metrics = summarize_binary_metrics(y_true_arr, best_variant_prob)
            best_calibration = {"kind": "identity", "method": "identity"}
            best_cal_metrics = None
            best_calibrated_prob = best_variant_prob
            for method in CALIBRATION_METHODS:
                cal_dict = _calibration_dict(method, y_true_arr, best_variant_prob)
                calibrated_raw = apply_calibration(pd.Series(best_variant_prob), cal_dict)
                calibrated = _clip_probs(np.asarray(calibrated_raw, dtype=float))
                metrics = summarize_binary_metrics(y_true_arr, calibrated)
                if best_cal_metrics is None or metrics["brier"] < best_cal_metrics["brier"]:
                    best_calibration = cal_dict
                    best_cal_metrics = metrics
                    best_calibrated_prob = calibrated

            market_preds_df = pd.DataFrame(payload_rows)
            market_preds_df["market_id"] = market_id
            market_preds_df["family"] = market_row["family"]
            market_preds_df["selection_key"] = market_row["selection_key"]
            market_preds_df["line"] = market_row.get("line")
            market_preds_df["variant_name"] = best_variant_name
            market_preds_df["calibration_method"] = best_calibration["method"]
            market_preds_df["y_true"] = y_true_arr
            market_preds_df["raw_model_prob"] = best_variant_prob
            market_preds_df["model_prob"] = best_calibrated_prob
            market_preds_df["brier_window"] = float(best_cal_metrics["brier"] if best_cal_metrics else base_metrics["brier"])
            market_preds_df["calibration_error_window"] = float(best_cal_metrics["calibration_error"] if best_cal_metrics else base_metrics["calibration_error"])
            per_market_predictions.extend(market_preds_df.to_dict(orient="records"))

    if progress is not None:
        progress("walkforward_windows", current=len(windows), total=len(windows), extra={"prediction_rows": len(per_market_predictions)})

    predictions_df = pd.DataFrame(per_market_predictions)
    if predictions_df.empty:
        raise ValueError("Autotune no generó predicciones walk-forward")

    market_rows: list[dict] = []
    picks_for_policy = []

    for market_id, g in predictions_df.groupby("market_id"):
        metrics = summarize_binary_metrics(g["y_true"], g["model_prob"])
        window_brier = g.groupby("window_id")["brier_window"].mean()
        variant_counts = g["variant_name"].value_counts(dropna=False)
        calibration_counts = g["calibration_method"].value_counts(dropna=False)
        support_profit = _market_supports_profit_eval(market_id)
        market_profit_df = pd.DataFrame()

        if support_profit:
            tmp = g.copy()
            tmp["odds"] = [_pick_odds_value(pd.Series(row.get("source_row", {})), market_id) for _, row in tmp.iterrows()]
            tmp = tmp.dropna(subset=["odds"]).copy()
            if not tmp.empty:
                tmp["implied_prob"] = 1.0 / tmp["odds"]
                tmp["edge"] = tmp["model_prob"] - tmp["implied_prob"]
                tmp["ev"] = (tmp["model_prob"] * tmp["odds"]) - 1.0
                tmp["fixture_key"] = tmp.get("fixture_key", _fixture_key_from_frame(tmp))
                tmp["stake"] = np.clip(1.5 + (tmp["ev"] * 12.0) + (tmp["edge"] * 8.0), 1.0, 4.0)
                tmp["won"] = tmp["y_true"].astype(int)
                tmp["profit"] = np.where(tmp["won"] == 1, tmp["stake"] * (tmp["odds"] - 1.0), -tmp["stake"])
                market_profit_df = tmp
                picks_for_policy.append(tmp)

        market_trade_summary = _summarize_policy_predictions(market_profit_df)
        summary = {
            **metrics,
            **market_trade_summary,
            "market_id": market_id,
            "family": str(g["family"].iloc[0]),
            "selection_key": str(g["selection_key"].iloc[0]),
            "line": g["line"].iloc[0],
            "n_windows": int(g["window_id"].nunique()),
            "window_brier_std": float(window_brier.std(ddof=0)) if len(window_brier) > 1 else 0.0,
            "best_variant": str(variant_counts.index[0]),
            "best_calibration_method": str(calibration_counts.index[0]),
            "profit_supported": bool(support_profit),
        }
        summary["objective_score"] = _objective_score(summary)
        summary["quality_status"] = "validated" if summary["sample_size_validation"] >= 250 and summary["n_windows"] >= 3 and summary["brier"] <= 0.26 and summary["calibration_error"] <= 0.10 else "training"
        summary["operational_status"] = "live_enabled" if summary["quality_status"] == "validated" and summary["family"] != "corners_ou" else "live_blocked"
        summary["live_enabled"] = summary["operational_status"] == "live_enabled"
        summary["notes"] = f"variant={summary['best_variant']} cal={summary['best_calibration_method']} objective={summary['objective_score']:.2f}"
        market_rows.append(summary)

    market_metrics_df = pd.DataFrame(market_rows).sort_values(["objective_score", "market_id"], ascending=[False, True]).reset_index(drop=True)

    policy_source_df = pd.concat(picks_for_policy, ignore_index=True) if picks_for_policy else pd.DataFrame()
    policy_rows = []
    best_policy: dict | None = None
    best_policy_score = -1e18
    best_policy_picks = pd.DataFrame()
    holdout_windows: list[int] = []

    if not policy_source_df.empty:
        enrich = market_metrics_df[["market_id", "roi", "positive_window_rate", "brier", "calibration_error", "objective_score", "profit_supported"]].rename(columns={"roi": "market_roi"})
        policy_source_df = policy_source_df.merge(enrich, on="market_id", how="left")
        policy_source_df["market_roi"] = policy_source_df["market_roi"].fillna(0.0)
        policy_source_df["positive_window_rate"] = policy_source_df["positive_window_rate"].fillna(0.0)
        policy_source_df["brier"] = policy_source_df["brier"].fillna(0.25)
        policy_source_df["calibration_error"] = policy_source_df["calibration_error"].fillna(0.10)

        train_policy_df, holdout_policy_df, holdout_windows = _split_policy_train_holdout(policy_source_df)

        total_policies = len(POLICY_GRID)
        for idx, policy in enumerate(POLICY_GRID, start=1):
            picked_train_base = _policy_pick_frame(train_policy_df, policy)
            picked_holdout_base = _policy_pick_frame(holdout_policy_df, policy)
            league_variants = _league_variant_candidates(picked_train_base)
            best_variant_row = None
            best_variant_score = -1e18
            for league_variant in league_variants:
                allowed_leagues = league_variant.get("allowed_leagues", [])
                picked_train = _apply_league_filter(picked_train_base, allowed_leagues)
                picked_holdout = _apply_league_filter(picked_holdout_base, allowed_leagues)
                picked = pd.concat([picked_train, picked_holdout], ignore_index=True)
                train_summary = _summarize_policy_predictions(picked_train)
                holdout_summary = _summarize_policy_predictions(picked_holdout)
                summary = _summarize_policy_predictions(picked)

                final_holdout_windows = holdout_windows[-2:] if len(holdout_windows) >= 2 else holdout_windows
                final_holdout_df = picked_holdout[picked_holdout["window_id"].isin(final_holdout_windows)].copy() if not picked_holdout.empty and final_holdout_windows else pd.DataFrame()
                final_holdout_summary = _summarize_policy_predictions(final_holdout_df)

                train_objective = (
                    train_summary["roi"] * 180.0
                    + train_summary["profit"] * 0.08
                    + train_summary["positive_window_rate"] * 10.0
                    + train_summary["window_coverage"] * 0.80
                    - abs(train_summary["max_drawdown"]) * 0.04
                )
                holdout_objective = (
                    holdout_summary["roi"] * 520.0
                    + holdout_summary["profit"] * 0.24
                    + holdout_summary["positive_window_rate"] * 24.0
                    + holdout_summary["window_coverage"] * 2.40
                    - abs(holdout_summary["max_drawdown"]) * 0.05
                )
                final_holdout_objective = (
                    final_holdout_summary["roi"] * 680.0
                    + final_holdout_summary["profit"] * 0.30
                    + final_holdout_summary["positive_window_rate"] * 30.0
                    - abs(final_holdout_summary["max_drawdown"]) * 0.06
                )
                objective = (train_objective * 0.20) + (holdout_objective * 0.45) + (final_holdout_objective * 0.35)
                if summary["picks"] == 0:
                    objective = -1e9
                if holdout_summary["picks"] == 0:
                    objective -= 180.0
                if holdout_summary["picks"] < 10:
                    objective -= 40.0
                if final_holdout_summary["picks"] == 0:
                    objective -= 220.0
                if final_holdout_summary["picks"] < 6:
                    objective -= 55.0
                if final_holdout_summary["roi"] < -0.05:
                    objective -= 180.0
                elif final_holdout_summary["roi"] < 0.0:
                    objective -= 60.0
                if summary["picks"] < 24:
                    objective -= 30.0
                elif summary["picks"] < 40:
                    objective -= 10.0
                if holdout_summary["profit"] > 0 and holdout_summary["roi"] > 0:
                    objective += 18.0
                if final_holdout_summary["profit"] > 0 and final_holdout_summary["roi"] > 0:
                    objective += 24.0
                if train_summary["profit"] > 0 and holdout_summary["profit"] > 0 and final_holdout_summary["profit"] > 0:
                    objective += 10.0
                tiebreak = _policy_tiebreak_score(policy, summary) + _league_filter_tiebreak(allowed_leagues)
                row = {
                    **policy,
                    **summary,
                    "league_filter_mode": str(league_variant.get("league_filter_mode", "all")),
                    "allowed_leagues": "|".join(str(x) for x in allowed_leagues) if allowed_leagues else "",
                    "train_picks": train_summary["picks"],
                    "train_profit": train_summary["profit"],
                    "train_roi": train_summary["roi"],
                    "holdout_picks": holdout_summary["picks"],
                    "holdout_profit": holdout_summary["profit"],
                    "holdout_roi": holdout_summary["roi"],
                    "holdout_positive_window_rate": holdout_summary["positive_window_rate"],
                    "final_holdout_windows": "|".join(str(x) for x in final_holdout_windows),
                    "final_holdout_picks": final_holdout_summary["picks"],
                    "final_holdout_profit": final_holdout_summary["profit"],
                    "final_holdout_roi": final_holdout_summary["roi"],
                    "objective_score": objective,
                    "tiebreak_score": tiebreak,
                }
                candidate_score = objective + (tiebreak * 1e-3)
                if candidate_score > best_variant_score:
                    best_variant_score = candidate_score
                    best_variant_row = row
                if summary["picks"] > 0 and holdout_summary["picks"] > 0 and final_holdout_summary["picks"] > 0 and candidate_score > best_policy_score:
                    best_policy_score = candidate_score
                    best_policy = dict(policy)
                    best_policy["league_filter_mode"] = str(league_variant.get("league_filter_mode", "all"))
                    best_policy["allowed_leagues"] = list(allowed_leagues)
                    best_policy_picks = picked.copy()
            if best_variant_row is not None:
                if progress is not None:
                    progress("policy_search", current=idx, total=total_policies, extra={"policy": best_variant_row["name"], "holdout_roi": f"{best_variant_row['holdout_roi']:.3f}", "final_roi": f"{best_variant_row['final_holdout_roi']:.3f}", "picks": best_variant_row['picks']})
                policy_rows.append(best_variant_row)

    policy_df = pd.DataFrame(policy_rows).sort_values(["objective_score", "holdout_roi", "roi", "profit", "picks", "tiebreak_score"], ascending=[False, False, False, False, False, False]).reset_index(drop=True) if policy_rows else pd.DataFrame()
    if best_policy is None and not policy_df.empty:
        nonzero_df = policy_df[policy_df["picks"] > 0].copy()
        if not nonzero_df.empty:
            chosen_name = str(nonzero_df.iloc[0]["name"])
            chosen_row = next((row for row in POLICY_GRID if row["name"] == chosen_name), None)
            if chosen_row is not None:
                best_policy = dict(chosen_row)
                best_policy_picks = _apply_league_filter(_policy_pick_frame(policy_source_df, best_policy), best_policy.get("allowed_leagues", []))
    if best_policy is None:
        best_policy = {"name": "fallback", "market_scope": "goals_ou_under_2_5", "min_edge": 0.00, "min_ev": 0.00, "min_model_prob": 0.42, "min_odds": 1.35, "max_odds": 2.80, "min_market_roi": -0.05, "max_picks_per_window": 8, "league_filter_mode": "all", "allowed_leagues": []}

    market_state_df = market_metrics_df.copy()
    market_state_df["policy_name"] = best_policy["name"]
    market_state_df["policy_min_edge"] = float(best_policy["min_edge"])
    market_state_df["policy_min_ev"] = float(best_policy["min_ev"])
    market_state_df["policy_min_model_prob"] = float(best_policy["min_model_prob"])
    market_state_df["policy_min_odds"] = float(best_policy.get("min_odds", 1.01))
    market_state_df["policy_max_odds"] = float(best_policy["max_odds"])
    market_state_df["policy_market_scope"] = str(best_policy.get("market_scope", "all"))
    market_state_df["policy_min_market_roi"] = float(best_policy.get("min_market_roi", -0.05))
    market_state_df["policy_max_picks_per_window"] = -1 if best_policy.get("max_picks_per_window") is None else int(best_policy.get("max_picks_per_window"))
    market_state_df["policy_league_filter_mode"] = str(best_policy.get("league_filter_mode", "all"))
    market_state_df["policy_allowed_leagues"] = "|".join(str(x) for x in best_policy.get("allowed_leagues", []))

    calibration_payload = {"method": "identity", "markets": {str(mid): {"kind": "identity", "method": "identity"} for mid in predictions_df["market_id"].unique().tolist()}}

    artifact_dir = Path(out_dir)
    artifact_dir.mkdir(parents=True, exist_ok=True)
    reports_dir = artifact_dir / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    validation_dir = artifact_dir / "validation"
    validation_dir.mkdir(parents=True, exist_ok=True)

    predictions_path = validation_dir / "autotune_predictions.csv"
    market_metrics_path = validation_dir / "market_metrics.csv"
    policy_path = validation_dir / "policy_leaderboard.csv"
    compact_policy_path = validation_dir / "policy_unique_leaderboard.csv"
    best_policy_path = validation_dir / "best_policy.json"
    report_path = reports_dir / "autotune_report.md"
    diagnostics_report_path = reports_dir / "policy_diagnostics.md"
    diagnostics_json_path = validation_dir / "policy_diagnostics.json"
    best_picks_path = validation_dir / "best_policy_picks.csv"
    market_breakdown_path = validation_dir / "best_policy_breakdown_by_market.csv"
    odds_breakdown_path = validation_dir / "best_policy_breakdown_by_odds.csv"
    league_breakdown_path = validation_dir / "best_policy_breakdown_by_league.csv"

    compact_policy_df = _compact_policy_leaderboard(policy_df)
    diagnostics, breakdown_market_df, breakdown_odds_df, breakdown_league_df = _diagnose_policy_behavior(policy_source_df, best_policy, best_policy_picks, policy_df, holdout_windows=holdout_windows)

    predictions_df.to_csv(predictions_path, index=False)
    market_metrics_df.to_csv(market_metrics_path, index=False)
    policy_df.to_csv(policy_path, index=False)
    compact_policy_df.to_csv(compact_policy_path, index=False)
    best_policy_picks.to_csv(best_picks_path, index=False)
    breakdown_market_df.to_csv(market_breakdown_path, index=False)
    breakdown_odds_df.to_csv(odds_breakdown_path, index=False)
    breakdown_league_df.to_csv(league_breakdown_path, index=False)
    diagnostics_json_path.write_text(json.dumps(diagnostics, ensure_ascii=False, indent=2), encoding="utf-8")
    best_policy_path.write_text(json.dumps(best_policy, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = [
        "# BetBotPro quantitative autotune report",
        "",
        f"- ventanas walk-forward: {predictions_df['window_id'].nunique()}",
        f"- mercados evaluados: {market_metrics_df['market_id'].nunique()}",
        f"- policy ganadora: {best_policy['name']}",
        f"- market_scope: {best_policy.get('market_scope', 'all')}",
        f"- min_edge: {best_policy['min_edge']:.4f}",
        f"- min_ev: {best_policy['min_ev']:.4f}",
        f"- min_model_prob: {best_policy['min_model_prob']:.4f}",
        f"- min_odds: {best_policy.get('min_odds', 1.01):.2f}",
        f"- max_odds: {best_policy['max_odds']:.2f}",
        f"- holdout_windows: {holdout_windows}",
        f"- min_market_roi: {best_policy.get('min_market_roi', -0.05):.2f}",
        f"- max_picks_per_window: {best_policy.get('max_picks_per_window', 'all')}",
        f"- league_filter_mode: {best_policy.get('league_filter_mode', 'all')}",
        f"- allowed_leagues: {best_policy.get('allowed_leagues', [])}",
        "",
        "## Top markets",
        "",
        _df_to_table(market_metrics_df.head(12)),
    ]
    if not compact_policy_df.empty:
        lines.extend(["", "## Policy leaderboard (unique outcomes)", "", _df_to_table(compact_policy_df.head(50))])
    report_path.write_text("\n".join(lines), encoding="utf-8")

    diag_lines = [
        "# BetBotPro policy diagnostics",
        "",
        "## Policy ganadora",
        "",
        json.dumps(best_policy, ensure_ascii=False, indent=2),
        "",
        "## Resumen policy ganadora",
        "",
        json.dumps(diagnostics.get("best_policy_summary", {}), ensure_ascii=False, indent=2),
        "",
        "## Embudo de filtros",
        "",
        _df_to_table(pd.DataFrame(diagnostics.get("filter_path", []))),
        "",
        "## Policies únicas top",
        "",
        _df_to_table(compact_policy_df.head(20)),
        "",
        "## Breakdown por mercado",
        "",
        _df_to_table(breakdown_market_df.head(20)),
        "",
        "## Breakdown por tramo de cuota",
        "",
        _df_to_table(breakdown_odds_df),
        "",
        "## Breakdown por liga",
        "",
        _df_to_table(breakdown_league_df.head(30)),
    ]
    diagnostics_report_path.write_text("\n".join(diag_lines), encoding="utf-8")

    return {
        "predictions_df": predictions_df,
        "market_metrics_df": market_metrics_df,
        "market_state_df": market_state_df,
        "policy_df": policy_df,
        "policy_unique_df": compact_policy_df,
        "best_policy": best_policy,
        "best_policy_picks": best_policy_picks,
        "calibration_payload": calibration_payload,
        "predictions_csv": str(predictions_path),
        "market_metrics_csv": str(market_metrics_path),
        "policy_leaderboard_csv": str(policy_path),
        "policy_unique_leaderboard_csv": str(compact_policy_path),
        "best_policy_json": str(best_policy_path),
        "autotune_report_md": str(report_path),
        "policy_diagnostics_json": str(diagnostics_json_path),
        "policy_diagnostics_md": str(diagnostics_report_path),
        "best_policy_picks_csv": str(best_picks_path),
        "best_policy_breakdown_by_market_csv": str(market_breakdown_path),
        "best_policy_breakdown_by_odds_csv": str(odds_breakdown_path),
        "best_policy_breakdown_by_league_csv": str(league_breakdown_path),
    }

```

---

## Archivo: `src/betbotpro/cli.py`

```python
from __future__ import annotations

from pathlib import Path

import pandas as pd
import typer
from rich import print

from betbotpro.config import SETTINGS
from betbotpro.markets.registry import build_market_registry
from betbotpro.pipeline import BetBotProV4
from betbotpro.strategy.market_state import load_market_state
from betbotpro.utils.logging import setup_logging

app = typer.Typer(add_completion=False)


@app.command("doctor")
def doctor() -> None:
    setup_logging()
    registry = build_market_registry()
    print({
        "project": SETTINGS.project_name,
        "active_leagues": SETTINGS.active_leagues,
        "goals_lines": SETTINGS.model.goals_lines,
        "corners_lines": SETTINGS.model.corners_lines,
        "registry_rows": len(registry),
        "data_dir": SETTINGS.data_dir,
        "artifacts_dir": SETTINGS.artifacts_dir,
        "telegram_configured": bool(SETTINGS.telegram_bot_token and SETTINGS.telegram_chat_id),
        "betfair_configured": bool(SETTINGS.betfair_app_key and SETTINGS.betfair_username and SETTINGS.betfair_password),
    })


@app.command("market-status")
def market_status(file: Path = Path("artifacts/market_state/market_state.csv")) -> None:
    setup_logging()
    if not file.exists():
        print(f"No existe todavía: {file}")
        return
    df = pd.read_csv(file)
    if df.empty:
        print("market_state vacío")
        return
    cols = [c for c in ["market_id", "family", "selection_key", "line", "quality_status", "operational_status", "live_enabled", "sample_size_validation", "notes"] if c in df.columns]
    print(df[cols].to_string(index=False))


@app.command("build-historical")
def build_historical() -> None:
    setup_logging()
    print("Usa data/historical.csv legado como base inicial. TODO: reconectar descarga football-data si quieres regenerarlo.")


@app.command()
def train(
    historical: Path = Path("data/historical.csv"),
    out_dir: Path = Path("artifacts"),
) -> None:
    setup_logging()
    bot = BetBotProV4()
    print(f"Iniciando train cuantitativo sobre {historical} -> {out_dir}")
    result = bot.train(historical, out_dir)
    print(result)
    if isinstance(result, dict) and result.get("train_log"):
        print(f"Log: {result['train_log']}")


@app.command()
def backtest(
    historical: Path = Path("data/historical.csv"),
    out_dir: Path = Path("artifacts"),
) -> None:
    setup_logging()
    bot = BetBotProV4()
    print(bot.backtest(historical, out_dir))


@app.command("fetch-live")
def fetch_live(out_dir: Path = Path("data")) -> None:
    setup_logging()
    bot = BetBotProV4()
    print(bot.fetch_live(out_dir))


@app.command("score-live")
def score_live(out_dir: Path = Path("data")) -> None:
    setup_logging()
    bot = BetBotProV4()
    print(bot.score_live(out_dir))


@app.command("run-live")
def run_live(out_dir: Path = Path("data")) -> None:
    setup_logging()
    bot = BetBotProV4()
    fetch = bot.fetch_live(out_dir)
    score = bot.score_live(out_dir)
    print({"fetch": fetch, "score": score})


if __name__ == "__main__":
    app()

```

---

## Archivo: `src/betbotpro/config.py`

```python
from __future__ import annotations

from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class RiskSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="RISK_")

    bankroll: float = 250.0
    base_kelly_fraction: float = 0.035
    max_stake_pct: float = 0.01
    max_total_exposure_pct: float = 0.04
    max_match_exposure_pct: float = 0.015
    max_market_family_exposure_pct: float = 0.02
    min_edge_pct_points: float = 0.04
    min_ev: float = 0.06
    min_odds: float = 1.45
    max_odds: float = 3.60


class ValidationSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="VALIDATION_")

    min_samples_training: int = 250
    min_samples_validated: int = 500
    min_samples_live: int = 800
    max_brier_validated: float = 0.28
    max_brier_live: float = 0.24
    max_log_loss_validated: float = 0.75
    max_log_loss_live: float = 0.68
    min_auc_validated: float = 0.53
    min_auc_live: float = 0.56
    min_accuracy_validated: float = 0.40
    min_accuracy_live: float = 0.46


class ModelSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="MODEL_")

    random_state: int = 42
    calibration: Literal["sigmoid", "isotonic"] = "sigmoid"
    goals_lines: tuple[float, ...] = (1.5, 2.5, 3.5, 4.5)
    corners_lines: tuple[float, ...] = (8.5, 9.5)
    min_train_size: int = 600
    retrain_every: int = 120
    max_train_window: int = 3000
    prob_clip_min: float = 0.03
    prob_clip_max: float = 0.92
    multiclass_prob_cap: float = 0.80
    draw_prob_cap: float = 0.42


class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    project_name: str = "betbotpro_v4_0_0_market_engine"
    data_dir: str = "data"
    artifacts_dir: str = "artifacts"

    leagues: tuple[str, ...] = ("EPL", "LaLiga", "Eredivisie", "Championship", "BelgianPro")
    active_leagues: tuple[str, ...] = ("LaLiga", "Eredivisie", "BelgianPro")

    telegram_bot_token: str | None = None
    telegram_chat_id: str | None = None

    betfair_app_key: str | None = None
    betfair_username: str | None = None
    betfair_password: str | None = None
    betfair_login_mode: str = "interactive"
    betfair_cert_file: str | None = None
    betfair_key_file: str | None = None
    betfair_jurisdiction: str = "es"

    risk: RiskSettings = RiskSettings()
    validation: ValidationSettings = ValidationSettings()
    model: ModelSettings = ModelSettings()

    @property
    def data_path(self) -> Path:
        return Path(self.data_dir)

    @property
    def artifacts_path(self) -> Path:
        return Path(self.artifacts_dir)


SETTINGS = AppSettings()
```

---

## Archivo: `src/betbotpro/pipeline.py`

```python
from __future__ import annotations

from pathlib import Path

from betbotpro.pipeline_backtest import run_backtest
from betbotpro.pipeline_live import fetch_live_snapshot, score_live
from betbotpro.pipeline_train import run_train


class BetBotProV4:
    def train(self, historical: Path, out_dir: Path) -> dict:
        return run_train(historical, out_dir)

    def backtest(self, historical: Path, out_dir: Path) -> dict:
        return run_backtest(historical, out_dir)

    def fetch_live(self, out_dir: Path) -> dict:
        return fetch_live_snapshot(out_dir)

    def score_live(self, out_dir: Path) -> dict:
        return score_live(out_dir)
```

---

## Archivo: `src/betbotpro/pipeline_backtest.py`

```python
from __future__ import annotations

from pathlib import Path

import pandas as pd


def _df_to_table(df: pd.DataFrame) -> str:
    try:
        return df.to_markdown(index=False)
    except Exception:
        if df.empty:
            return "(sin datos)"
        return df.to_csv(index=False)

from betbotpro.models.calibrators import fit_market_calibrators, calibrate_market_probability
from betbotpro.models.goals_poisson import fit_goals_poisson_model, predict_market_probability
from betbotpro.strategy.risk import cap_stake
from betbotpro.validation.walkforward import build_walkforward_windows, split_window


def _pick_odds_col(df: pd.DataFrame, candidates: list[str]) -> str | None:
    for c in candidates:
        if c in df.columns:
            return c
    return None


def _simulate_window(train_df: pd.DataFrame, valid_df: pd.DataFrame) -> pd.DataFrame:
    if train_df.empty or valid_df.empty:
        return pd.DataFrame()

    goals_model = fit_goals_poisson_model(train_df)
    calibrators = fit_market_calibrators(train_df, method="sigmoid")

    over_col = _pick_odds_col(valid_df, ["Avg>2.5", "B365>2.5", "P>2.5"])
    under_col = _pick_odds_col(valid_df, ["Avg<2.5", "B365<2.5", "P<2.5"])
    if over_col is None or under_col is None:
        return pd.DataFrame()

    rows = []
    for _, row in valid_df.iterrows():
        for market_id, odds_col, outcome in [
            ("goals_ou_over_2_5", over_col, 1 if float(row["goals_home"]) + float(row["goals_away"]) > 2.5 else 0),
            ("goals_ou_under_2_5", under_col, 1 if float(row["goals_home"]) + float(row["goals_away"]) < 2.5 else 0),
        ]:
            odds = pd.to_numeric(row.get(odds_col), errors="coerce")
            if pd.isna(odds) or float(odds) <= 1.01:
                continue
            base_prob = predict_market_probability(goals_model, str(row["league"]), str(row["home"]), str(row["away"]), market_id)
            model_prob = calibrate_market_probability(base_prob, market_id, calibrators)
            implied_prob = 1.0 / float(odds)
            edge = model_prob - implied_prob
            ev = (model_prob * float(odds)) - 1.0
            if edge < 0.01 or ev < 0.01:
                continue
            stake = cap_stake(250.0, 0.01)
            profit = stake * (float(odds) - 1.0) if outcome == 1 else -stake
            rows.append({
                "date": row["date"],
                "league": row["league"],
                "home": row["home"],
                "away": row["away"],
                "market_id": market_id,
                "odds": float(odds),
                "model_prob": float(model_prob),
                "implied_prob": float(implied_prob),
                "edge": float(edge),
                "ev": float(ev),
                "won": int(outcome),
                "stake": float(stake),
                "profit": float(profit),
            })
    return pd.DataFrame(rows)


def _summarize_picks(picks_df: pd.DataFrame) -> pd.DataFrame:
    if picks_df.empty:
        return pd.DataFrame(columns=["market_id", "picks", "wins", "hit_rate", "profit", "roi"])
    g = picks_df.groupby("market_id").agg(
        picks=("market_id", "size"),
        wins=("won", "sum"),
        profit=("profit", "sum"),
        stake=("stake", "sum"),
    ).reset_index()
    g["hit_rate"] = g["wins"] / g["picks"]
    g["roi"] = g["profit"] / g["stake"]
    return g.sort_values("roi", ascending=False).reset_index(drop=True)


def _write_backtest_report(path: Path, summary_df: pd.DataFrame, picks_df: pd.DataFrame, windows: int) -> None:
    total_profit = float(picks_df["profit"].sum()) if not picks_df.empty else 0.0
    total_stake = float(picks_df["stake"].sum()) if not picks_df.empty else 0.0
    roi = (total_profit / total_stake) if total_stake > 0 else 0.0
    hit_rate = float(picks_df["won"].mean()) if not picks_df.empty else 0.0

    lines = [
        "# Backtest report v4.1",
        "",
        f"- ventanas walk-forward: {windows}",
        f"- picks simulados: {len(picks_df)}",
        f"- stake total: {total_stake:.2f}",
        f"- profit total: {total_profit:.2f}",
        f"- ROI total: {roi:.4f}",
        f"- hit rate: {hit_rate:.4f}",
        "",
    ]
    if not summary_df.empty:
        lines.append("## Resumen por mercado")
        lines.append("")
        lines.append(_df_to_table(summary_df))
    path.write_text("\n".join(lines), encoding="utf-8")


def run_backtest(historical: Path, out_dir: Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    validation_dir = out_dir / "validation"
    reports_dir = out_dir / "reports"
    validation_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    if not historical.exists():
        raise FileNotFoundError(f"No existe historical.csv: {historical}")

    historical_df = pd.read_csv(historical)
    if historical_df.empty:
        raise ValueError(f"historical.csv está vacío: {historical}")

    windows = build_walkforward_windows(historical_df)
    simulated_parts = []
    for window in windows:
        train_df, valid_df = split_window(historical_df, window)
        part = _simulate_window(train_df, valid_df)
        if not part.empty:
            simulated_parts.append(part)

    picks_df = pd.concat(simulated_parts, ignore_index=True) if simulated_parts else pd.DataFrame()
    summary_df = _summarize_picks(picks_df)

    picks_csv = validation_dir / "simulated_picks.csv"
    metrics_csv = validation_dir / "backtest_market_metrics.csv"
    report_md = reports_dir / "backtest_report.md"

    picks_df.to_csv(picks_csv, index=False)
    summary_df.to_csv(metrics_csv, index=False)
    _write_backtest_report(report_md, summary_df, picks_df, len(windows))

    total_profit = float(picks_df["profit"].sum()) if not picks_df.empty else 0.0
    total_stake = float(picks_df["stake"].sum()) if not picks_df.empty else 0.0
    roi = (total_profit / total_stake) if total_stake > 0 else 0.0

    return {
        "historical": str(historical),
        "walkforward_windows": len(windows),
        "simulated_picks": int(len(picks_df)),
        "total_profit": total_profit,
        "total_stake": total_stake,
        "roi": roi,
        "simulated_picks_csv": str(picks_csv),
        "backtest_market_metrics_csv": str(metrics_csv),
        "backtest_report_md": str(report_md),
    }

```

---

## Archivo: `src/betbotpro/pipeline_live.py`

```python
from __future__ import annotations

from pathlib import Path

import pandas as pd
from pandas.errors import EmptyDataError

from betbotpro.data.betfair_auth import login_betfair
from betbotpro.data.betfair_catalogue import fetch_market_books, fetch_market_catalogue
from betbotpro.data.betfair_normalize import build_live_snapshots
from betbotpro.live.filters import apply_live_market_filters
from betbotpro.live.scorer import score_live_candidates
from betbotpro.markets.availability import availability_from_betfair_catalogue
from betbotpro.strategy.risk import apply_flat_risk
from betbotpro.strategy.selector import select_top_candidates
from betbotpro.utils.notify import send_pick_notifications, telegram_enabled


def _load_market_state(out_dir: Path) -> pd.DataFrame:
    path = out_dir / "market_state" / "market_state.csv"
    if not path.exists():
        raise FileNotFoundError(f"No existe market_state.csv: {path}")
    return pd.read_csv(path)


def _load_catalogue_snapshot(snapshot_path: Path) -> pd.DataFrame:
    if not snapshot_path.exists():
        return pd.DataFrame(columns=["betfair_market_type"])
    try:
        return pd.read_csv(snapshot_path)
    except EmptyDataError:
        return pd.DataFrame(columns=["betfair_market_type"])


def _load_fixture_odds_snapshot(snapshot_path: Path) -> pd.DataFrame:
    cols = [
        "fixture_id",
        "league",
        "raw_league",
        "canonical_league",
        "league_supported",
        "home_team",
        "away_team",
        "kickoff_utc",
        "market_id",
        "family",
        "selection_key",
        "line",
        "odds",
        "model_prob",
        "betfair_market_id",
        "selection_id",
        "betfair_market_type",
        "model_coverage_ok",
    ]
    if not snapshot_path.exists():
        return pd.DataFrame(columns=cols)
    try:
        return pd.read_csv(snapshot_path)
    except EmptyDataError:
        return pd.DataFrame(columns=cols)


def _resolve_artifacts_dir(out_dir: Path) -> Path:
    out_dir = Path(out_dir)

    market_state_path = out_dir / "market_state" / "market_state.csv"
    model_path = out_dir / "models" / "goals_poisson.json"

    if market_state_path.exists() or model_path.exists():
        return out_dir

    return Path("artifacts")


def fetch_betfair_snapshots(
    live_dir: Path,
    hours_ahead: int = 168,
    model_path: Path | None = None,
) -> dict:
    live_dir = Path(live_dir)
    live_dir.mkdir(parents=True, exist_ok=True)

    session = login_betfair()
    catalogue_df = fetch_market_catalogue(
        session,
        hours_ahead=hours_ahead,
        max_results=1000,
        use_market_type_filter=True,
    )

    market_ids = (
        catalogue_df["betfair_market_id"].dropna().astype(str).tolist()
        if not catalogue_df.empty
        else []
    )
    books_df = fetch_market_books(session, market_ids)

    if model_path is None:
        model_path = Path("artifacts") / "models" / "goals_poisson.json"

    catalogue_snapshot_df, fixture_odds_df = build_live_snapshots(
        catalogue_df,
        books_df,
        model_path=model_path,
    )

    catalogue_snapshot_path = live_dir / "catalogue_snapshot.csv"
    fixture_odds_path = live_dir / "fixture_odds_snapshot.csv"

    catalogue_snapshot_df.to_csv(catalogue_snapshot_path, index=False)
    fixture_odds_df.to_csv(fixture_odds_path, index=False)

    return {
        "catalogue_snapshot_path": str(catalogue_snapshot_path),
        "fixture_odds_path": str(fixture_odds_path),
        "catalogue_rows": len(catalogue_snapshot_df),
        "fixture_odds_rows": len(fixture_odds_df),
    }


def fetch_live_snapshot(out_dir: Path, hours_ahead: int = 168) -> dict:
    artifacts_dir = _resolve_artifacts_dir(out_dir)
    live_dir = Path("data") / "live"
    live_dir.mkdir(parents=True, exist_ok=True)

    model_path = artifacts_dir / "models" / "goals_poisson.json"

    return fetch_betfair_snapshots(
        live_dir=live_dir,
        hours_ahead=hours_ahead,
        model_path=model_path,
    )


def run_live(
    out_dir: Path,
    snapshot_path: Path | None = None,
    fixture_odds_path: Path | None = None,
    send_telegram: bool = True,
    auto_fetch_betfair: bool = False,
    hours_ahead: int = 168,
) -> dict:
    out_dir = _resolve_artifacts_dir(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    live_dir = Path("data") / "live"
    live_dir.mkdir(parents=True, exist_ok=True)

    if auto_fetch_betfair:
        fetch_betfair_snapshots(
            live_dir=live_dir,
            hours_ahead=hours_ahead,
            model_path=out_dir / "models" / "goals_poisson.json",
        )

    market_state_df = _load_market_state(out_dir)

    if snapshot_path is None:
        snapshot_path = live_dir / "catalogue_snapshot.csv"

    if fixture_odds_path is None:
        fixture_odds_path = live_dir / "fixture_odds_snapshot.csv"

    catalogue_df = _load_catalogue_snapshot(snapshot_path)
    availability_df = availability_from_betfair_catalogue(catalogue_df)
    live_df = apply_live_market_filters(market_state_df, availability_df)

    fixture_odds_df = _load_fixture_odds_snapshot(fixture_odds_path)
    candidates_df = score_live_candidates(live_df, fixture_odds_df)

    picks_df = select_top_candidates(
        candidates_df,
        min_edge=0.01,
        min_ev=0.01,
        max_picks=3,
        max_per_family=2,
        max_per_fixture=1,
    )

    picks_df = apply_flat_risk(picks_df, bankroll=250.0, max_stake_pct=0.01)

    telegram_results = []
    if send_telegram and telegram_enabled() and not picks_df.empty:
        telegram_results = send_pick_notifications(picks_df)

    availability_csv = live_dir / "availability_snapshot.csv"
    live_view_csv = live_dir / "live_market_view.csv"
    candidates_csv = live_dir / "candidates.csv"
    picks_csv = live_dir / "picks.csv"

    availability_df.to_csv(availability_csv, index=False)
    live_df.to_csv(live_view_csv, index=False)
    candidates_df.to_csv(candidates_csv, index=False)
    picks_df.to_csv(picks_csv, index=False)

    return {
        "market_state_rows": len(market_state_df),
        "catalogue_rows": len(catalogue_df),
        "availability_rows": len(availability_df),
        "live_view_rows": len(live_df),
        "fixture_odds_rows": len(fixture_odds_df),
        "candidate_rows": len(candidates_df),
        "pick_rows": len(picks_df),
        "telegram_sent": len(telegram_results),
        "availability_csv": str(availability_csv),
        "live_view_csv": str(live_view_csv),
        "candidates_csv": str(candidates_csv),
        "picks_csv": str(picks_csv),
        "live_allowed_now": int(live_df["live_allowed_now"].fillna(False).sum()) if not live_df.empty else 0,
    }


def score_live(out_dir: Path) -> dict:
    return run_live(
        out_dir=_resolve_artifacts_dir(out_dir),
        send_telegram=True,
        auto_fetch_betfair=False,
    )
```

---

## Archivo: `src/betbotpro/pipeline_train.py`

```python
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


def _df_to_table(df: pd.DataFrame) -> str:
    try:
        return df.to_markdown(index=False)
    except Exception:
        if df.empty:
            return "(sin datos)"
        return df.to_csv(index=False)

from betbotpro.autotune import run_autotune
from betbotpro.markets.registry import build_market_registry
from betbotpro.models.corners_ml import fit_corners_model, save_corners_model
from betbotpro.models.goals_poisson import fit_goals_poisson_model, save_goals_poisson_model
from betbotpro.models.match_odds_model import fit_match_odds_model, save_match_odds_model
from betbotpro.models.model_store import build_manifest, save_manifest
from betbotpro.validation.market_state_builder import build_market_state
from betbotpro.utils.progress import TrainProgressReporter


def _write_validation_report(path: Path, validation_df: pd.DataFrame, market_state_df: pd.DataFrame, policy_df: pd.DataFrame | None = None) -> None:
    validated = int((validation_df["quality_status"] == "validated").sum()) if not validation_df.empty else 0
    live_enabled = int(market_state_df["live_enabled"].fillna(False).sum()) if not market_state_df.empty else 0
    lines = [
        "# BetBotPro v4.6 quantitative validation report",
        "",
        f"- markets evaluados: {len(validation_df)}",
        f"- markets validated: {validated}",
        f"- markets live_enabled: {live_enabled}",
        "",
    ]
    if not validation_df.empty:
        top = validation_df.sort_values(["objective_score", "brier"], ascending=[False, True]).head(12)
        lines.append("## Top markets")
        lines.append("")
        lines.append(_df_to_table(top))
    if policy_df is not None and not policy_df.empty:
        lines.append("")
        lines.append("## Policy leaderboard")
        lines.append("")
        lines.append(_df_to_table(policy_df))
    path.write_text("\n".join(lines), encoding="utf-8")


def run_train(historical: Path, out_dir: Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    validation_dir = out_dir / "validation"
    market_state_dir = out_dir / "market_state"
    models_dir = out_dir / "models"
    calibration_dir = out_dir / "calibration"

    for d in [validation_dir, market_state_dir, models_dir, calibration_dir]:
        d.mkdir(parents=True, exist_ok=True)

    progress_log = out_dir / "logs" / "train.log"
    reporter = TrainProgressReporter(log_path=progress_log)

    reporter.phase(1, "Cargando histórico", detail=str(historical))
    if not historical.exists():
        raise FileNotFoundError(f"No existe historical.csv: {historical}")

    historical_df = pd.read_csv(historical)
    if historical_df.empty:
        raise ValueError(f"historical.csv está vacío: {historical}")

    reporter.phase(2, "Construyendo registry")
    registry = pd.DataFrame(build_market_registry())
    registry.to_csv(validation_dir / "registry_snapshot.csv", index=False)

    reporter.phase(3, "Autotune walk-forward", detail=f"rows={len(historical_df)}")
    autotune = run_autotune(historical_df, out_dir, progress=reporter.update)
    validation_df = autotune["market_metrics_df"]
    market_state_df = build_market_state(autotune["market_state_df"])
    policy_df = autotune["policy_df"]

    validation_df.to_csv(validation_dir / "market_metrics.csv", index=False)
    validation_df.to_json(validation_dir / "market_metrics.json", orient="records", force_ascii=False, indent=2)

    market_state_df.to_csv(market_state_dir / "market_state.csv", index=False)
    market_state_dir.joinpath("market_state.json").write_text(
        market_state_df.to_json(orient="records", force_ascii=False, indent=2),
        encoding="utf-8",
    )

    best_policy = autotune["best_policy"]
    (market_state_dir / "best_policy.json").write_text(json.dumps(best_policy, ensure_ascii=False, indent=2), encoding="utf-8")

    reporter.phase(4, "Entrenando modelos finales")
    goals_model = fit_goals_poisson_model(historical_df)
    goals_model_path = models_dir / "goals_poisson.json"
    save_goals_poisson_model(goals_model, goals_model_path)

    match_odds_model = fit_match_odds_model(historical_df, goals_model)
    match_odds_model_path = models_dir / "match_odds_model.json"
    save_match_odds_model(match_odds_model, match_odds_model_path)

    corners_model = fit_corners_model(historical_df)
    corners_model_path = models_dir / "corners_model.json"
    save_corners_model(corners_model, corners_model_path)

    calibrators = {"method": "identity", "markets": {str(mid): {"kind": "identity", "method": "identity"} for mid in validation_df["market_id"].tolist()}}
    calibrators_path = calibration_dir / "calibrators.json"
    calibrators_path.write_text(json.dumps(calibrators, ensure_ascii=False, indent=2), encoding="utf-8")

    reporter.phase(5, "Escribiendo artefactos")
    validation_report_path = validation_dir / "validation_report.md"
    _write_validation_report(validation_report_path, validation_df, market_state_df, policy_df)

    model_manifest_path = models_dir / "manifest.json"
    save_manifest(
        build_manifest(
            goals_poisson=str(goals_model_path.name),
            match_odds=str(match_odds_model_path.name),
            corners=str(corners_model_path.name),
        ),
        model_manifest_path,
    )
    calibration_manifest_path = calibration_dir / "manifest.json"
    save_manifest(build_manifest(calibrators=str(calibrators_path.name)), calibration_manifest_path)

    reporter.phase(6, "Finalizando")
    reporter.done(detail=f"validation_rows={len(validation_df)} | best_policy={best_policy.get('name', 'n/a')}")

    return {
        "historical": str(historical),
        "historical_rows": len(historical_df),
        "registry_rows": len(registry),
        "validation_rows": len(validation_df),
        "market_state_rows": len(market_state_df),
        "market_metrics_csv": str(validation_dir / "market_metrics.csv"),
        "market_metrics_json": str(validation_dir / "market_metrics.json"),
        "market_state_csv": str(market_state_dir / "market_state.csv"),
        "market_state_json": str(market_state_dir / "market_state.json"),
        "goals_model_json": str(goals_model_path),
        "match_odds_model_json": str(match_odds_model_path),
        "corners_model_json": str(corners_model_path),
        "calibrators_json": str(calibrators_path),
        "validation_report_md": str(validation_report_path),
        "model_manifest_json": str(model_manifest_path),
        "calibration_manifest_json": str(calibration_manifest_path),
        "policy_leaderboard_csv": autotune["policy_leaderboard_csv"],
        "best_policy_json": autotune["best_policy_json"],
        "autotune_predictions_csv": autotune["predictions_csv"],
        "autotune_report_md": autotune["autotune_report_md"],
        "best_policy_picks_csv": autotune["best_policy_picks_csv"],
        "policy_unique_leaderboard_csv": autotune["policy_unique_leaderboard_csv"],
        "policy_diagnostics_json": autotune["policy_diagnostics_json"],
        "policy_diagnostics_md": autotune["policy_diagnostics_md"],
        "best_policy_breakdown_by_market_csv": autotune["best_policy_breakdown_by_market_csv"],
        "best_policy_breakdown_by_odds_csv": autotune["best_policy_breakdown_by_odds_csv"],
        "best_policy_breakdown_by_league_csv": autotune["best_policy_breakdown_by_league_csv"],
        "train_log": str(progress_log),
    }

```

---

## Archivo: `tmp_out_small/reports/autotune_report.md`

```
# BetBotPro quantitative autotune report

- ventanas walk-forward: 1
- mercados evaluados: 18
- policy ganadora: p_e+0.000_v+0.005_p0.54_o2.4
- min_edge: 0.0000
- min_ev: 0.0050
- min_model_prob: 0.5400
- max_odds: 2.40

## Top markets

|   sample_size_validation |    brier |   log_loss |   hit_rate |   calibration_error |   picks |   wins |   profit |   stake |   roi |   max_drawdown |   positive_window_rate | market_id            | family      | selection_key   |   line |   n_windows |   window_brier_std | best_variant   | best_calibration_method   | profit_supported   |   objective_score | quality_status   | operational_status   | live_enabled   | notes                                           |
|-------------------------:|---------:|-----------:|-----------:|--------------------:|--------:|-------:|---------:|--------:|------:|---------------:|-----------------------:|:---------------------|:------------|:----------------|-------:|------------:|-------------------:|:---------------|:--------------------------|:-------------------|------------------:|:-----------------|:---------------------|:---------------|:------------------------------------------------|
|                      658 | 0.133692 |   0.437523 |          0 |          0.00211332 |       0 |      0 |        0 |       0 |     0 |              0 |                      0 | goals_ou_under_4_5   | goals_ou    | under           |    4.5 |           1 |                  0 | aggressive     | isotonic                  | False              |          -3.78456 | training         | live_blocked         | False          | variant=aggressive cal=isotonic objective=-3.78 |
|                      658 | 0.133692 |   0.437523 |          0 |          0.00211332 |       0 |      0 |        0 |       0 |     0 |              0 |                      0 | goals_ou_over_4_5    | goals_ou    | over            |    4.5 |           1 |                  0 | aggressive     | isotonic                  | False              |          -3.78456 | training         | live_blocked         | False          | variant=aggressive cal=isotonic objective=-3.78 |
|                      658 | 0.167506 |   0.517625 |          0 |          0.00298287 |       0 |      0 |        0 |       0 |     0 |              0 |                      0 | goals_ou_under_1_5   | goals_ou    | under           |    1.5 |           1 |                  0 | balanced       | sigmoid                   | False              |          -4.6473  | training         | live_blocked         | False          | variant=balanced cal=sigmoid objective=-4.65    |
|                      658 | 0.167506 |   0.517625 |          0 |          0.00298287 |       0 |      0 |        0 |       0 |     0 |              0 |                      0 | goals_ou_over_1_5    | goals_ou    | over            |    1.5 |           1 |                  0 | balanced       | sigmoid                   | False              |          -4.6473  | training         | live_blocked         | False          | variant=balanced cal=sigmoid objective=-4.65    |
|                      658 | 0.183783 |   0.552428 |          0 |          0.00445914 |       0 |      0 |        0 |       0 |     0 |              0 |                      0 | match_odds_draw      | match_odds  | draw            |  nan   |           1 |                  0 | defensive      | identity                  | False              |          -5.08375 | training         | live_blocked         | False          | variant=defensive cal=identity objective=-5.08  |
|                      658 | 0.192315 |   0.565241 |          0 |          0.0271606  |       0 |      0 |        0 |       0 |     0 |              0 |                      0 | match_odds_away      | match_odds  | away            |  nan   |           1 |                  0 | aggressive     | identity                  | False              |          -5.75109 | training         | live_blocked         | False          | variant=aggressive cal=identity objective=-5.75 |
|                      658 | 0.213172 |   0.617534 |          0 |          0.00656704 |       0 |      0 |        0 |       0 |     0 |              0 |                      0 | corners_ou_over_8_5  | corners_ou  | over            |    8.5 |           1 |                  0 | balanced       | sigmoid                   | False              |          -5.86063 | training         | live_blocked         | False          | variant=balanced cal=sigmoid objective=-5.86    |
|                      658 | 0.213174 |   0.617539 |          0 |          0.00658307 |       0 |      0 |        0 |       0 |     0 |              0 |                      0 | corners_ou_under_8_5 | corners_ou  | under           |    8.5 |           1 |                  0 | balanced       | sigmoid                   | False              |          -5.861   | training         | live_blocked         | False          | variant=balanced cal=sigmoid objective=-5.86    |
|                      658 | 0.193909 |   0.569039 |          0 |          0.0325962  |       0 |      0 |        0 |       0 |     0 |              0 |                      0 | draw_no_bet_away     | draw_no_bet | away            |  nan   |           1 |                  0 | aggressive     | sigmoid                   | False              |          -5.89964 | training         | live_blocked         | False          | variant=aggressive cal=sigmoid objective=-5.90  |
|                      658 | 0.217914 |   0.624227 |          0 |          0.0177534  |       0 |      0 |        0 |       0 |     0 |              0 |                      0 | match_odds_home      | match_odds  | home            |  nan   |           1 |                  0 | aggressive     | identity                  | False              |          -6.20291 | training         | live_blocked         | False          | variant=aggressive cal=identity objective=-6.20 |
|                      658 | 0.225863 |   0.643852 |          0 |          0.0087549  |       0 |      0 |        0 |       0 |     0 |              0 |                      0 | goals_ou_under_3_5   | goals_ou    | under           |    3.5 |           1 |                  0 | aggressive     | sigmoid                   | False              |          -6.22168 | training         | live_blocked         | False          | variant=aggressive cal=sigmoid objective=-6.22  |
|                      658 | 0.225863 |   0.643852 |          0 |          0.0087549  |       0 |      0 |        0 |       0 |     0 |              0 |                      0 | goals_ou_over_3_5    | goals_ou    | over            |    3.5 |           1 |                  0 | aggressive     | sigmoid                   | False              |          -6.22168 | training         | live_blocked         | False          | variant=aggressive cal=sigmoid objective=-6.22  |

## Policy leaderboard

| name                         |   min_edge |   min_ev |   min_model_prob |   max_odds |   min_market_roi |   picks |   wins |    profit |   stake |         roi |   hit_rate |   max_drawdown |   positive_window_rate |   objective_score |
|:-----------------------------|-----------:|---------:|-----------------:|-----------:|-----------------:|--------:|-------:|----------:|--------:|------------:|-----------:|---------------:|-----------------------:|------------------:|
| p_e+0.000_v+0.005_p0.54_o2.4 |      0     |    0.005 |             0.54 |        2.4 |            -0.03 |     191 |    111 |  27.3052  | 581.504 |  0.0469562  |   0.581152 |       -36.2266 |                      1 |         21.7812   |
| p_e+0.000_v+0.005_p0.54_o3.2 |      0     |    0.005 |             0.54 |        3.2 |            -0.03 |     201 |    115 |  27.9052  | 621.504 |  0.0448995  |   0.572139 |       -36.2266 |                      1 |         21.7444   |
| p_e+0.000_v+0.005_p0.54_o4.2 |      0     |    0.005 |             0.54 |        4.2 |            -0.03 |     201 |    115 |  27.9052  | 621.504 |  0.0448995  |   0.572139 |       -36.2266 |                      1 |         21.7444   |
| p_e+0.000_v+0.005_p0.54_o5.5 |      0     |    0.005 |             0.54 |        5.5 |            -0.03 |     201 |    115 |  27.9052  | 621.504 |  0.0448995  |   0.572139 |       -36.2266 |                      1 |         21.7444   |
| p_e+0.005_v+0.000_p0.54_o2.4 |      0.005 |    0     |             0.54 |        2.4 |            -0.03 |     188 |    108 |  24.419   | 576.692 |  0.0423432  |   0.574468 |       -36.2266 |                      1 |         20.894    |
| p_e+0.005_v+0.005_p0.54_o2.4 |      0.005 |    0.005 |             0.54 |        2.4 |            -0.03 |     188 |    108 |  24.419   | 576.692 |  0.0423432  |   0.574468 |       -36.2266 |                      1 |         20.894    |
| p_e+0.005_v+0.000_p0.54_o3.2 |      0.005 |    0     |             0.54 |        3.2 |            -0.03 |     198 |    112 |  25.019   | 616.692 |  0.0405697  |   0.565657 |       -36.2266 |                      1 |         20.8912   |
| p_e+0.005_v+0.000_p0.54_o4.2 |      0.005 |    0     |             0.54 |        4.2 |            -0.03 |     198 |    112 |  25.019   | 616.692 |  0.0405697  |   0.565657 |       -36.2266 |                      1 |         20.8912   |
| p_e+0.005_v+0.000_p0.54_o5.5 |      0.005 |    0     |             0.54 |        5.5 |            -0.03 |     198 |    112 |  25.019   | 616.692 |  0.0405697  |   0.565657 |       -36.2266 |                      1 |         20.8912   |
| p_e+0.005_v+0.005_p0.54_o3.2 |      0.005 |    0.005 |             0.54 |        3.2 |            -0.03 |     198 |    112 |  25.019   | 616.692 |  0.0405697  |   0.565657 |       -36.2266 |                      1 |         20.8912   |
| p_e+0.005_v+0.005_p0.54_o4.2 |      0.005 |    0.005 |             0.54 |        4.2 |            -0.03 |     198 |    112 |  25.019   | 616.692 |  0.0405697  |   0.565657 |       -36.2266 |                      1 |         20.8912   |
| p_e+0.005_v+0.005_p0.54_o5.5 |      0.005 |    0.005 |             0.54 |        5.5 |            -0.03 |     198 |    112 |  25.019   | 616.692 |  0.0405697  |   0.565657 |       -36.2266 |                      1 |         20.8912   |
| p_e+0.000_v+0.000_p0.54_o3.2 |      0     |    0     |             0.54 |        3.2 |            -0.03 |     208 |    118 |  24.6972  | 632.339 |  0.0390569  |   0.567308 |       -36.2266 |                      1 |         20.8275   |
| p_e+0.000_v+0.000_p0.54_o4.2 |      0     |    0     |             0.54 |        4.2 |            -0.03 |     208 |    118 |  24.6972  | 632.339 |  0.0390569  |   0.567308 |       -36.2266 |                      1 |         20.8275   |
| p_e+0.000_v+0.000_p0.54_o5.5 |      0     |    0     |             0.54 |        5.5 |            -0.03 |     208 |    118 |  24.6972  | 632.339 |  0.0390569  |   0.567308 |       -36.2266 |                      1 |         20.8275   |
| p_e+0.000_v+0.000_p0.54_o2.4 |      0     |    0     |             0.54 |        2.4 |            -0.03 |     198 |    114 |  24.0972  | 592.339 |  0.0406815  |   0.575758 |       -36.2266 |                      1 |         20.8124   |
| p_e+0.000_v+0.010_p0.54_o2.4 |      0     |    0.01  |             0.54 |        2.4 |            -0.03 |     185 |    106 |  24.0793  | 571.754 |  0.0421148  |   0.572973 |       -36.2266 |                      1 |         20.7876   |
| p_e+0.005_v+0.010_p0.54_o2.4 |      0.005 |    0.01  |             0.54 |        2.4 |            -0.03 |     185 |    106 |  24.0793  | 571.754 |  0.0421148  |   0.572973 |       -36.2266 |                      1 |         20.7876   |
| p_e+0.000_v+0.010_p0.54_o3.2 |      0     |    0.01  |             0.54 |        3.2 |            -0.03 |     195 |    110 |  24.6793  | 611.754 |  0.0403419  |   0.564103 |       -36.2266 |                      1 |         20.7849   |
| p_e+0.000_v+0.010_p0.54_o4.2 |      0     |    0.01  |             0.54 |        4.2 |            -0.03 |     195 |    110 |  24.6793  | 611.754 |  0.0403419  |   0.564103 |       -36.2266 |                      1 |         20.7849   |
| p_e+0.000_v+0.010_p0.54_o5.5 |      0     |    0.01  |             0.54 |        5.5 |            -0.03 |     195 |    110 |  24.6793  | 611.754 |  0.0403419  |   0.564103 |       -36.2266 |                      1 |         20.7849   |
| p_e+0.005_v+0.010_p0.54_o3.2 |      0.005 |    0.01  |             0.54 |        3.2 |            -0.03 |     195 |    110 |  24.6793  | 611.754 |  0.0403419  |   0.564103 |       -36.2266 |                      1 |         20.7849   |
| p_e+0.005_v+0.010_p0.54_o4.2 |      0.005 |    0.01  |             0.54 |        4.2 |            -0.03 |     195 |    110 |  24.6793  | 611.754 |  0.0403419  |   0.564103 |       -36.2266 |                      1 |         20.7849   |
| p_e+0.005_v+0.010_p0.54_o5.5 |      0.005 |    0.01  |             0.54 |        5.5 |            -0.03 |     195 |    110 |  24.6793  | 611.754 |  0.0403419  |   0.564103 |       -36.2266 |                      1 |         20.7849   |
| p_e+0.010_v+0.000_p0.54_o3.2 |      0.01  |    0     |             0.54 |        3.2 |            -0.03 |     187 |    104 |  20.8641  | 598.02  |  0.0348887  |   0.55615  |       -36.2266 |                      1 |         19.629    |
| p_e+0.010_v+0.000_p0.54_o4.2 |      0.01  |    0     |             0.54 |        4.2 |            -0.03 |     187 |    104 |  20.8641  | 598.02  |  0.0348887  |   0.55615  |       -36.2266 |                      1 |         19.629    |
| p_e+0.010_v+0.000_p0.54_o5.5 |      0.01  |    0     |             0.54 |        5.5 |            -0.03 |     187 |    104 |  20.8641  | 598.02  |  0.0348887  |   0.55615  |       -36.2266 |                      1 |         19.629    |
| p_e+0.010_v+0.005_p0.54_o3.2 |      0.01  |    0.005 |             0.54 |        3.2 |            -0.03 |     187 |    104 |  20.8641  | 598.02  |  0.0348887  |   0.55615  |       -36.2266 |                      1 |         19.629    |
| p_e+0.010_v+0.005_p0.54_o4.2 |      0.01  |    0.005 |             0.54 |        4.2 |            -0.03 |     187 |    104 |  20.8641  | 598.02  |  0.0348887  |   0.55615  |       -36.2266 |                      1 |         19.629    |
| p_e+0.010_v+0.005_p0.54_o5.5 |      0.01  |    0.005 |             0.54 |        5.5 |            -0.03 |     187 |    104 |  20.8641  | 598.02  |  0.0348887  |   0.55615  |       -36.2266 |                      1 |         19.629    |
| p_e+0.010_v+0.010_p0.54_o3.2 |      0.01  |    0.01  |             0.54 |        3.2 |            -0.03 |     187 |    104 |  20.8641  | 598.02  |  0.0348887  |   0.55615  |       -36.2266 |                      1 |         19.629    |
| p_e+0.010_v+0.010_p0.54_o4.2 |      0.01  |    0.01  |             0.54 |        4.2 |            -0.03 |     187 |    104 |  20.8641  | 598.02  |  0.0348887  |   0.55615  |       -36.2266 |                      1 |         19.629    |
| p_e+0.010_v+0.010_p0.54_o5.5 |      0.01  |    0.01  |             0.54 |        5.5 |            -0.03 |     187 |    104 |  20.8641  | 598.02  |  0.0348887  |   0.55615  |       -36.2266 |                      1 |         19.629    |
| p_e+0.010_v+0.015_p0.54_o3.2 |      0.01  |    0.015 |             0.54 |        3.2 |            -0.03 |     187 |    104 |  20.8641  | 598.02  |  0.0348887  |   0.55615  |       -36.2266 |                      1 |         19.629    |
| p_e+0.010_v+0.015_p0.54_o4.2 |      0.01  |    0.015 |             0.54 |        4.2 |            -0.03 |     187 |    104 |  20.8641  | 598.02  |  0.0348887  |   0.55615  |       -36.2266 |                      1 |         19.629    |
| p_e+0.010_v+0.015_p0.54_o5.5 |      0.01  |    0.015 |             0.54 |        5.5 |            -0.03 |     187 |    104 |  20.8641  | 598.02  |  0.0348887  |   0.55615  |       -36.2266 |                      1 |         19.629    |
| p_e+0.010_v+0.000_p0.54_o2.4 |      0.01  |    0     |             0.54 |        2.4 |            -0.03 |     177 |    100 |  20.2641  | 558.02  |  0.0363143  |   0.564972 |       -36.2266 |                      1 |         19.5901   |
| p_e+0.010_v+0.005_p0.54_o2.4 |      0.01  |    0.005 |             0.54 |        2.4 |            -0.03 |     177 |    100 |  20.2641  | 558.02  |  0.0363143  |   0.564972 |       -36.2266 |                      1 |         19.5901   |
| p_e+0.010_v+0.010_p0.54_o2.4 |      0.01  |    0.01  |             0.54 |        2.4 |            -0.03 |     177 |    100 |  20.2641  | 558.02  |  0.0363143  |   0.564972 |       -36.2266 |                      1 |         19.5901   |
| p_e+0.010_v+0.015_p0.54_o2.4 |      0.01  |    0.015 |             0.54 |        2.4 |            -0.03 |     177 |    100 |  20.2641  | 558.02  |  0.0363143  |   0.564972 |       -36.2266 |                      1 |         19.5901   |
| p_e+0.000_v+0.015_p0.54_o3.2 |      0     |    0.015 |             0.54 |        3.2 |            -0.03 |     189 |    105 |  20.2319  | 601.539 |  0.0336336  |   0.555556 |       -36.2266 |                      1 |         19.4452   |
| p_e+0.000_v+0.015_p0.54_o4.2 |      0     |    0.015 |             0.54 |        4.2 |            -0.03 |     189 |    105 |  20.2319  | 601.539 |  0.0336336  |   0.555556 |       -36.2266 |                      1 |         19.4452   |
| p_e+0.000_v+0.015_p0.54_o5.5 |      0     |    0.015 |             0.54 |        5.5 |            -0.03 |     189 |    105 |  20.2319  | 601.539 |  0.0336336  |   0.555556 |       -36.2266 |                      1 |         19.4452   |
| p_e+0.005_v+0.015_p0.54_o3.2 |      0.005 |    0.015 |             0.54 |        3.2 |            -0.03 |     189 |    105 |  20.2319  | 601.539 |  0.0336336  |   0.555556 |       -36.2266 |                      1 |         19.4452   |
| p_e+0.005_v+0.015_p0.54_o4.2 |      0.005 |    0.015 |             0.54 |        4.2 |            -0.03 |     189 |    105 |  20.2319  | 601.539 |  0.0336336  |   0.555556 |       -36.2266 |                      1 |         19.4452   |
| p_e+0.005_v+0.015_p0.54_o5.5 |      0.005 |    0.015 |             0.54 |        5.5 |            -0.03 |     189 |    105 |  20.2319  | 601.539 |  0.0336336  |   0.555556 |       -36.2266 |                      1 |         19.4452   |
| p_e+0.000_v+0.015_p0.54_o2.4 |      0     |    0.015 |             0.54 |        2.4 |            -0.03 |     179 |    101 |  19.6319  | 561.539 |  0.0349609  |   0.564246 |       -36.2266 |                      1 |         19.3944   |
| p_e+0.005_v+0.015_p0.54_o2.4 |      0.005 |    0.015 |             0.54 |        2.4 |            -0.03 |     179 |    101 |  19.6319  | 561.539 |  0.0349609  |   0.564246 |       -36.2266 |                      1 |         19.3944   |
| p_e+0.000_v+0.005_p0.50_o2.4 |      0     |    0.005 |             0.5  |        2.4 |            -0.03 |     237 |    131 |  17.8724  | 714.248 |  0.0250226  |   0.552743 |       -40.7653 |                      1 |         18.7143   |
| p_e+0.005_v+0.000_p0.50_o2.4 |      0.005 |    0     |             0.5  |        2.4 |            -0.03 |     233 |    128 |  16.6289  | 707.793 |  0.0234941  |   0.549356 |       -40.7653 |                      1 |         18.3466   |
| p_e+0.005_v+0.005_p0.50_o2.4 |      0.005 |    0.005 |             0.5  |        2.4 |            -0.03 |     233 |    128 |  16.6289  | 707.793 |  0.0234941  |   0.549356 |       -40.7653 |                      1 |         18.3466   |
| p_e+0.000_v+0.010_p0.50_o2.4 |      0     |    0.01  |             0.5  |        2.4 |            -0.03 |     230 |    126 |  16.2892  | 702.855 |  0.0231758  |   0.547826 |       -40.7653 |                      1 |         18.2294   |
| p_e+0.005_v+0.010_p0.50_o2.4 |      0.005 |    0.01  |             0.5  |        2.4 |            -0.03 |     230 |    126 |  16.2892  | 702.855 |  0.0231758  |   0.547826 |       -40.7653 |                      1 |         18.2294   |
| p_e+0.000_v+0.005_p0.50_o3.2 |      0     |    0.005 |             0.5  |        3.2 |            -0.03 |     248 |    135 |  14.4724  | 758.248 |  0.0190866  |   0.544355 |       -40.7653 |                      1 |         17.827    |
| p_e+0.000_v+0.005_p0.50_o4.2 |      0     |    0.005 |             0.5  |        4.2 |            -0.03 |     248 |    135 |  14.4724  | 758.248 |  0.0190866  |   0.544355 |       -40.7653 |                      1 |         17.827    |
| p_e+0.000_v+0.005_p0.50_o5.5 |      0     |    0.005 |             0.5  |        5.5 |            -0.03 |     248 |    135 |  14.4724  | 758.248 |  0.0190866  |   0.544355 |       -40.7653 |                      1 |         17.827    |
| p_e+0.010_v+0.000_p0.50_o2.4 |      0.01  |    0     |             0.5  |        2.4 |            -0.03 |     221 |    120 |  14.2362  | 687.359 |  0.0207115  |   0.542986 |       -40.7653 |                      1 |         17.5934   |
| p_e+0.010_v+0.005_p0.50_o2.4 |      0.01  |    0.005 |             0.5  |        2.4 |            -0.03 |     221 |    120 |  14.2362  | 687.359 |  0.0207115  |   0.542986 |       -40.7653 |                      1 |         17.5934   |
| p_e+0.010_v+0.010_p0.50_o2.4 |      0.01  |    0.01  |             0.5  |        2.4 |            -0.03 |     221 |    120 |  14.2362  | 687.359 |  0.0207115  |   0.542986 |       -40.7653 |                      1 |         17.5934   |
| p_e+0.010_v+0.015_p0.50_o2.4 |      0.01  |    0.015 |             0.5  |        2.4 |            -0.03 |     221 |    120 |  14.2362  | 687.359 |  0.0207115  |   0.542986 |       -40.7653 |                      1 |         17.5934   |
| p_e+0.005_v+0.000_p0.50_o3.2 |      0.005 |    0     |             0.5  |        3.2 |            -0.03 |     244 |    132 |  13.2289  | 751.793 |  0.0175965  |   0.540984 |       -40.7653 |                      1 |         17.4639   |
| p_e+0.005_v+0.000_p0.50_o4.2 |      0.005 |    0     |             0.5  |        4.2 |            -0.03 |     244 |    132 |  13.2289  | 751.793 |  0.0175965  |   0.540984 |       -40.7653 |                      1 |         17.4639   |
| p_e+0.005_v+0.000_p0.50_o5.5 |      0.005 |    0     |             0.5  |        5.5 |            -0.03 |     244 |    132 |  13.2289  | 751.793 |  0.0175965  |   0.540984 |       -40.7653 |                      1 |         17.4639   |
| p_e+0.005_v+0.005_p0.50_o3.2 |      0.005 |    0.005 |             0.5  |        3.2 |            -0.03 |     244 |    132 |  13.2289  | 751.793 |  0.0175965  |   0.540984 |       -40.7653 |                      1 |         17.4639   |
| p_e+0.005_v+0.005_p0.50_o4.2 |      0.005 |    0.005 |             0.5  |        4.2 |            -0.03 |     244 |    132 |  13.2289  | 751.793 |  0.0175965  |   0.540984 |       -40.7653 |                      1 |         17.4639   |
| p_e+0.005_v+0.005_p0.50_o5.5 |      0.005 |    0.005 |             0.5  |        5.5 |            -0.03 |     244 |    132 |  13.2289  | 751.793 |  0.0175965  |   0.540984 |       -40.7653 |                      1 |         17.4639   |
| p_e+0.000_v+0.010_p0.50_o3.2 |      0     |    0.01  |             0.5  |        3.2 |            -0.03 |     241 |    130 |  12.8892  | 746.855 |  0.017258   |   0.539419 |       -40.7653 |                      1 |         17.3443   |
| p_e+0.000_v+0.010_p0.50_o4.2 |      0     |    0.01  |             0.5  |        4.2 |            -0.03 |     241 |    130 |  12.8892  | 746.855 |  0.017258   |   0.539419 |       -40.7653 |                      1 |         17.3443   |
| p_e+0.000_v+0.010_p0.50_o5.5 |      0     |    0.01  |             0.5  |        5.5 |            -0.03 |     241 |    130 |  12.8892  | 746.855 |  0.017258   |   0.539419 |       -40.7653 |                      1 |         17.3443   |
| p_e+0.005_v+0.010_p0.50_o3.2 |      0.005 |    0.01  |             0.5  |        3.2 |            -0.03 |     241 |    130 |  12.8892  | 746.855 |  0.017258   |   0.539419 |       -40.7653 |                      1 |         17.3443   |
| p_e+0.005_v+0.010_p0.50_o4.2 |      0.005 |    0.01  |             0.5  |        4.2 |            -0.03 |     241 |    130 |  12.8892  | 746.855 |  0.017258   |   0.539419 |       -40.7653 |                      1 |         17.3443   |
| p_e+0.005_v+0.010_p0.50_o5.5 |      0.005 |    0.01  |             0.5  |        5.5 |            -0.03 |     241 |    130 |  12.8892  | 746.855 |  0.017258   |   0.539419 |       -40.7653 |                      1 |         17.3443   |
| p_e+0.015_v+0.000_p0.54_o3.2 |      0.015 |    0     |             0.54 |        3.2 |            -0.03 |     178 |     96 |  12.4452  | 581.283 |  0.02141    |   0.539326 |       -36.2266 |                      1 |         17.0347   |
| p_e+0.015_v+0.000_p0.54_o4.2 |      0.015 |    0     |             0.54 |        4.2 |            -0.03 |     178 |     96 |  12.4452  | 581.283 |  0.02141    |   0.539326 |       -36.2266 |                      1 |         17.0347   |
| p_e+0.015_v+0.000_p0.54_o5.5 |      0.015 |    0     |             0.54 |        5.5 |            -0.03 |     178 |     96 |  12.4452  | 581.283 |  0.02141    |   0.539326 |       -36.2266 |                      1 |         17.0347   |
| p_e+0.015_v+0.005_p0.54_o3.2 |      0.015 |    0.005 |             0.54 |        3.2 |            -0.03 |     178 |     96 |  12.4452  | 581.283 |  0.02141    |   0.539326 |       -36.2266 |                      1 |         17.0347   |
| p_e+0.015_v+0.005_p0.54_o4.2 |      0.015 |    0.005 |             0.54 |        4.2 |            -0.03 |     178 |     96 |  12.4452  | 581.283 |  0.02141    |   0.539326 |       -36.2266 |                      1 |         17.0347   |
| p_e+0.015_v+0.005_p0.54_o5.5 |      0.015 |    0.005 |             0.54 |        5.5 |            -0.03 |     178 |     96 |  12.4452  | 581.283 |  0.02141    |   0.539326 |       -36.2266 |                      1 |         17.0347   |
| p_e+0.015_v+0.010_p0.54_o3.2 |      0.015 |    0.01  |             0.54 |        3.2 |            -0.03 |     178 |     96 |  12.4452  | 581.283 |  0.02141    |   0.539326 |       -36.2266 |                      1 |         17.0347   |
| p_e+0.015_v+0.010_p0.54_o4.2 |      0.015 |    0.01  |             0.54 |        4.2 |            -0.03 |     178 |     96 |  12.4452  | 581.283 |  0.02141    |   0.539326 |       -36.2266 |                      1 |         17.0347   |
| p_e+0.015_v+0.010_p0.54_o5.5 |      0.015 |    0.01  |             0.54 |        5.5 |            -0.03 |     178 |     96 |  12.4452  | 581.283 |  0.02141    |   0.539326 |       -36.2266 |                      1 |         17.0347   |
| p_e+0.015_v+0.015_p0.54_o3.2 |      0.015 |    0.015 |             0.54 |        3.2 |            -0.03 |     178 |     96 |  12.4452  | 581.283 |  0.02141    |   0.539326 |       -36.2266 |                      1 |         17.0347   |
| p_e+0.015_v+0.015_p0.54_o4.2 |      0.015 |    0.015 |             0.54 |        4.2 |            -0.03 |     178 |     96 |  12.4452  | 581.283 |  0.02141    |   0.539326 |       -36.2266 |                      1 |         17.0347   |
| p_e+0.015_v+0.015_p0.54_o5.5 |      0.015 |    0.015 |             0.54 |        5.5 |            -0.03 |     178 |     96 |  12.4452  | 581.283 |  0.02141    |   0.539326 |       -36.2266 |                      1 |         17.0347   |
| p_e+0.000_v+0.015_p0.50_o2.4 |      0     |    0.015 |             0.5  |        2.4 |            -0.03 |     224 |    121 |  11.8419  | 692.64  |  0.0170967  |   0.540179 |       -40.7653 |                      1 |         16.9652   |
| p_e+0.005_v+0.015_p0.50_o2.4 |      0.005 |    0.015 |             0.5  |        2.4 |            -0.03 |     224 |    121 |  11.8419  | 692.64  |  0.0170967  |   0.540179 |       -40.7653 |                      1 |         16.9652   |
| p_e+0.015_v+0.000_p0.54_o2.4 |      0.015 |    0     |             0.54 |        2.4 |            -0.03 |     168 |     92 |  11.8452  | 541.283 |  0.0218836  |   0.547619 |       -36.2266 |                      1 |         16.8815   |
| p_e+0.015_v+0.005_p0.54_o2.4 |      0.015 |    0.005 |             0.54 |        2.4 |            -0.03 |     168 |     92 |  11.8452  | 541.283 |  0.0218836  |   0.547619 |       -36.2266 |                      1 |         16.8815   |
| p_e+0.015_v+0.010_p0.54_o2.4 |      0.015 |    0.01  |             0.54 |        2.4 |            -0.03 |     168 |     92 |  11.8452  | 541.283 |  0.0218836  |   0.547619 |       -36.2266 |                      1 |         16.8815   |
| p_e+0.015_v+0.015_p0.54_o2.4 |      0.015 |    0.015 |             0.54 |        2.4 |            -0.03 |     168 |     92 |  11.8452  | 541.283 |  0.0218836  |   0.547619 |       -36.2266 |                      1 |         16.8815   |
| p_e+0.000_v+0.000_p0.50_o2.4 |      0     |    0     |             0.5  |        2.4 |            -0.03 |     247 |    134 |  10.0699  | 729.677 |  0.0138004  |   0.54251  |       -40.7653 |                      1 |         16.7374   |
| p_e+0.010_v+0.000_p0.50_o3.2 |      0.01  |    0     |             0.5  |        3.2 |            -0.03 |     232 |    124 |  10.8362  | 731.359 |  0.0148166  |   0.534483 |       -40.7653 |                      1 |         16.711    |
| p_e+0.010_v+0.000_p0.50_o4.2 |      0.01  |    0     |             0.5  |        4.2 |            -0.03 |     232 |    124 |  10.8362  | 731.359 |  0.0148166  |   0.534483 |       -40.7653 |                      1 |         16.711    |
| p_e+0.010_v+0.000_p0.50_o5.5 |      0.01  |    0     |             0.5  |        5.5 |            -0.03 |     232 |    124 |  10.8362  | 731.359 |  0.0148166  |   0.534483 |       -40.7653 |                      1 |         16.711    |
| p_e+0.010_v+0.005_p0.50_o3.2 |      0.01  |    0.005 |             0.5  |        3.2 |            -0.03 |     232 |    124 |  10.8362  | 731.359 |  0.0148166  |   0.534483 |       -40.7653 |                      1 |         16.711    |
| p_e+0.010_v+0.005_p0.50_o4.2 |      0.01  |    0.005 |             0.5  |        4.2 |            -0.03 |     232 |    124 |  10.8362  | 731.359 |  0.0148166  |   0.534483 |       -40.7653 |                      1 |         16.711    |
| p_e+0.010_v+0.005_p0.50_o5.5 |      0.01  |    0.005 |             0.5  |        5.5 |            -0.03 |     232 |    124 |  10.8362  | 731.359 |  0.0148166  |   0.534483 |       -40.7653 |                      1 |         16.711    |
| p_e+0.010_v+0.010_p0.50_o3.2 |      0.01  |    0.01  |             0.5  |        3.2 |            -0.03 |     232 |    124 |  10.8362  | 731.359 |  0.0148166  |   0.534483 |       -40.7653 |                      1 |         16.711    |
| p_e+0.010_v+0.010_p0.50_o4.2 |      0.01  |    0.01  |             0.5  |        4.2 |            -0.03 |     232 |    124 |  10.8362  | 731.359 |  0.0148166  |   0.534483 |       -40.7653 |                      1 |         16.711    |
| p_e+0.010_v+0.010_p0.50_o5.5 |      0.01  |    0.01  |             0.5  |        5.5 |            -0.03 |     232 |    124 |  10.8362  | 731.359 |  0.0148166  |   0.534483 |       -40.7653 |                      1 |         16.711    |
| p_e+0.010_v+0.015_p0.50_o3.2 |      0.01  |    0.015 |             0.5  |        3.2 |            -0.03 |     232 |    124 |  10.8362  | 731.359 |  0.0148166  |   0.534483 |       -40.7653 |                      1 |         16.711    |
| p_e+0.010_v+0.015_p0.50_o4.2 |      0.01  |    0.015 |             0.5  |        4.2 |            -0.03 |     232 |    124 |  10.8362  | 731.359 |  0.0148166  |   0.534483 |       -40.7653 |                      1 |         16.711    |
| p_e+0.010_v+0.015_p0.50_o5.5 |      0.01  |    0.015 |             0.5  |        5.5 |            -0.03 |     232 |    124 |  10.8362  | 731.359 |  0.0148166  |   0.534483 |       -40.7653 |                      1 |         16.711    |
| p_e+0.015_v+0.000_p0.50_o2.4 |      0.015 |    0     |             0.5  |        2.4 |            -0.03 |     210 |    112 |   9.65189 | 666.787 |  0.0144752  |   0.533333 |       -40.7653 |                      1 |         16.2216   |
| p_e+0.015_v+0.005_p0.50_o2.4 |      0.015 |    0.005 |             0.5  |        2.4 |            -0.03 |     210 |    112 |   9.65189 | 666.787 |  0.0144752  |   0.533333 |       -40.7653 |                      1 |         16.2216   |
| p_e+0.015_v+0.010_p0.50_o2.4 |      0.015 |    0.01  |             0.5  |        2.4 |            -0.03 |     210 |    112 |   9.65189 | 666.787 |  0.0144752  |   0.533333 |       -40.7653 |                      1 |         16.2216   |
| p_e+0.015_v+0.015_p0.50_o2.4 |      0.015 |    0.015 |             0.5  |        2.4 |            -0.03 |     210 |    112 |   9.65189 | 666.787 |  0.0144752  |   0.533333 |       -40.7653 |                      1 |         16.2216   |
| p_e+0.000_v+0.015_p0.50_o3.2 |      0     |    0.015 |             0.5  |        3.2 |            -0.03 |     235 |    125 |   8.44188 | 736.64  |  0.01146    |   0.531915 |       -40.7653 |                      1 |         16.1138   |
| p_e+0.000_v+0.015_p0.50_o4.2 |      0     |    0.015 |             0.5  |        4.2 |            -0.03 |     235 |    125 |   8.44188 | 736.64  |  0.01146    |   0.531915 |       -40.7653 |                      1 |         16.1138   |
| p_e+0.000_v+0.015_p0.50_o5.5 |      0     |    0.015 |             0.5  |        5.5 |            -0.03 |     235 |    125 |   8.44188 | 736.64  |  0.01146    |   0.531915 |       -40.7653 |                      1 |         16.1138   |
| p_e+0.005_v+0.015_p0.50_o3.2 |      0.005 |    0.015 |             0.5  |        3.2 |            -0.03 |     235 |    125 |   8.44188 | 736.64  |  0.01146    |   0.531915 |       -40.7653 |                      1 |         16.1138   |
| p_e+0.005_v+0.015_p0.50_o4.2 |      0.005 |    0.015 |             0.5  |        4.2 |            -0.03 |     235 |    125 |   8.44188 | 736.64  |  0.01146    |   0.531915 |       -40.7653 |                      1 |         16.1138   |
| p_e+0.005_v+0.015_p0.50_o5.5 |      0.005 |    0.015 |             0.5  |        5.5 |            -0.03 |     235 |    125 |   8.44188 | 736.64  |  0.01146    |   0.531915 |       -40.7653 |                      1 |         16.1138   |
| p_e+0.000_v+0.000_p0.50_o3.2 |      0     |    0     |             0.5  |        3.2 |            -0.03 |     258 |    138 |   6.66985 | 773.677 |  0.00862098 |   0.534884 |       -40.7653 |                      1 |         15.8209   |
| p_e+0.000_v+0.000_p0.50_o4.2 |      0     |    0     |             0.5  |        4.2 |            -0.03 |     258 |    138 |   6.66985 | 773.677 |  0.00862098 |   0.534884 |       -40.7653 |                      1 |         15.8209   |
| p_e+0.000_v+0.000_p0.50_o5.5 |      0     |    0     |             0.5  |        5.5 |            -0.03 |     258 |    138 |   6.66985 | 773.677 |  0.00862098 |   0.534884 |       -40.7653 |                      1 |         15.8209   |
| p_e+0.015_v+0.000_p0.50_o3.2 |      0.015 |    0     |             0.5  |        3.2 |            -0.03 |     221 |    116 |   6.25189 | 710.787 |  0.00879572 |   0.524887 |       -40.7653 |                      1 |         15.3651   |
| p_e+0.015_v+0.000_p0.50_o4.2 |      0.015 |    0     |             0.5  |        4.2 |            -0.03 |     221 |    116 |   6.25189 | 710.787 |  0.00879572 |   0.524887 |       -40.7653 |                      1 |         15.3651   |
| p_e+0.015_v+0.000_p0.50_o5.5 |      0.015 |    0     |             0.5  |        5.5 |            -0.03 |     221 |    116 |   6.25189 | 710.787 |  0.00879572 |   0.524887 |       -40.7653 |                      1 |         15.3651   |
| p_e+0.015_v+0.005_p0.50_o3.2 |      0.015 |    0.005 |             0.5  |        3.2 |            -0.03 |     221 |    116 |   6.25189 | 710.787 |  0.00879572 |   0.524887 |       -40.7653 |                      1 |         15.3651   |
| p_e+0.015_v+0.005_p0.50_o4.2 |      0.015 |    0.005 |             0.5  |        4.2 |            -0.03 |     221 |    116 |   6.25189 | 710.787 |  0.00879572 |   0.524887 |       -40.7653 |                      1 |         15.3651   |
| p_e+0.015_v+0.005_p0.50_o5.5 |      0.015 |    0.005 |             0.5  |        5.5 |            -0.03 |     221 |    116 |   6.25189 | 710.787 |  0.00879572 |   0.524887 |       -40.7653 |                      1 |         15.3651   |
| p_e+0.015_v+0.010_p0.50_o3.2 |      0.015 |    0.01  |             0.5  |        3.2 |            -0.03 |     221 |    116 |   6.25189 | 710.787 |  0.00879572 |   0.524887 |       -40.7653 |                      1 |         15.3651   |
| p_e+0.015_v+0.010_p0.50_o4.2 |      0.015 |    0.01  |             0.5  |        4.2 |            -0.03 |     221 |    116 |   6.25189 | 710.787 |  0.00879572 |   0.524887 |       -40.7653 |                      1 |         15.3651   |
| p_e+0.015_v+0.010_p0.50_o5.5 |      0.015 |    0.01  |             0.5  |        5.5 |            -0.03 |     221 |    116 |   6.25189 | 710.787 |  0.00879572 |   0.524887 |       -40.7653 |                      1 |         15.3651   |
| p_e+0.015_v+0.015_p0.50_o3.2 |      0.015 |    0.015 |             0.5  |        3.2 |            -0.03 |     221 |    116 |   6.25189 | 710.787 |  0.00879572 |   0.524887 |       -40.7653 |                      1 |         15.3651   |
| p_e+0.015_v+0.015_p0.50_o4.2 |      0.015 |    0.015 |             0.5  |        4.2 |            -0.03 |     221 |    116 |   6.25189 | 710.787 |  0.00879572 |   0.524887 |       -40.7653 |                      1 |         15.3651   |
| p_e+0.015_v+0.015_p0.50_o5.5 |      0.015 |    0.015 |             0.5  |        5.5 |            -0.03 |     221 |    116 |   6.25189 | 710.787 |  0.00879572 |   0.524887 |       -40.7653 |                      1 |         15.3651   |
| p_e+0.010_v+0.000_p0.46_o3.2 |      0.01  |    0     |             0.46 |        3.2 |            -0.03 |     251 |    130 |  -8.2305  | 790.64  | -0.0104099  |   0.517928 |       -54.0098 |                      0 |         -0.482634 |
| p_e+0.010_v+0.000_p0.46_o4.2 |      0.01  |    0     |             0.46 |        4.2 |            -0.03 |     251 |    130 |  -8.2305  | 790.64  | -0.0104099  |   0.517928 |       -54.0098 |                      0 |         -0.482634 |
| p_e+0.010_v+0.000_p0.46_o5.5 |      0.01  |    0     |             0.46 |        5.5 |            -0.03 |     251 |    130 |  -8.2305  | 790.64  | -0.0104099  |   0.517928 |       -54.0098 |                      0 |         -0.482634 |
| p_e+0.010_v+0.005_p0.46_o3.2 |      0.01  |    0.005 |             0.46 |        3.2 |            -0.03 |     251 |    130 |  -8.2305  | 790.64  | -0.0104099  |   0.517928 |       -54.0098 |                      0 |         -0.482634 |
| p_e+0.010_v+0.005_p0.46_o4.2 |      0.01  |    0.005 |             0.46 |        4.2 |            -0.03 |     251 |    130 |  -8.2305  | 790.64  | -0.0104099  |   0.517928 |       -54.0098 |                      0 |         -0.482634 |
| p_e+0.010_v+0.005_p0.46_o5.5 |      0.01  |    0.005 |             0.46 |        5.5 |            -0.03 |     251 |    130 |  -8.2305  | 790.64  | -0.0104099  |   0.517928 |       -54.0098 |                      0 |         -0.482634 |
| p_e+0.010_v+0.010_p0.46_o3.2 |      0.01  |    0.01  |             0.46 |        3.2 |            -0.03 |     251 |    130 |  -8.2305  | 790.64  | -0.0104099  |   0.517928 |       -54.0098 |                      0 |         -0.482634 |
| p_e+0.010_v+0.010_p0.46_o4.2 |      0.01  |    0.01  |             0.46 |        4.2 |            -0.03 |     251 |    130 |  -8.2305  | 790.64  | -0.0104099  |   0.517928 |       -54.0098 |                      0 |         -0.482634 |
| p_e+0.010_v+0.010_p0.46_o5.5 |      0.01  |    0.01  |             0.46 |        5.5 |            -0.03 |     251 |    130 |  -8.2305  | 790.64  | -0.0104099  |   0.517928 |       -54.0098 |                      0 |         -0.482634 |
| p_e+0.010_v+0.015_p0.46_o3.2 |      0.01  |    0.015 |             0.46 |        3.2 |            -0.03 |     251 |    130 |  -8.2305  | 790.64  | -0.0104099  |   0.517928 |       -54.0098 |                      0 |         -0.482634 |
| p_e+0.010_v+0.015_p0.46_o4.2 |      0.01  |    0.015 |             0.46 |        4.2 |            -0.03 |     251 |    130 |  -8.2305  | 790.64  | -0.0104099  |   0.517928 |       -54.0098 |                      0 |         -0.482634 |
| p_e+0.010_v+0.015_p0.46_o5.5 |      0.01  |    0.015 |             0.46 |        5.5 |            -0.03 |     251 |    130 |  -8.2305  | 790.64  | -0.0104099  |   0.517928 |       -54.0098 |                      0 |         -0.482634 |
| p_e+0.005_v+0.000_p0.46_o3.2 |      0.005 |    0     |             0.46 |        3.2 |            -0.03 |     265 |    138 |  -9.28137 | 814.518 | -0.0113949  |   0.520755 |       -54.0098 |                      0 |         -0.705922 |
| p_e+0.005_v+0.000_p0.46_o4.2 |      0.005 |    0     |             0.46 |        4.2 |            -0.03 |     265 |    138 |  -9.28137 | 814.518 | -0.0113949  |   0.520755 |       -54.0098 |                      0 |         -0.705922 |
| p_e+0.005_v+0.000_p0.46_o5.5 |      0.005 |    0     |             0.46 |        5.5 |            -0.03 |     265 |    138 |  -9.28137 | 814.518 | -0.0113949  |   0.520755 |       -54.0098 |                      0 |         -0.705922 |
| p_e+0.005_v+0.005_p0.46_o3.2 |      0.005 |    0.005 |             0.46 |        3.2 |            -0.03 |     265 |    138 |  -9.28137 | 814.518 | -0.0113949  |   0.520755 |       -54.0098 |                      0 |         -0.705922 |
| p_e+0.005_v+0.005_p0.46_o4.2 |      0.005 |    0.005 |             0.46 |        4.2 |            -0.03 |     265 |    138 |  -9.28137 | 814.518 | -0.0113949  |   0.520755 |       -54.0098 |                      0 |         -0.705922 |
| p_e+0.005_v+0.005_p0.46_o5.5 |      0.005 |    0.005 |             0.46 |        5.5 |            -0.03 |     265 |    138 |  -9.28137 | 814.518 | -0.0113949  |   0.520755 |       -54.0098 |                      0 |         -0.705922 |
| p_e+0.000_v+0.010_p0.46_o3.2 |      0     |    0.01  |             0.46 |        3.2 |            -0.03 |     262 |    136 |  -9.62108 | 809.579 | -0.011884   |   0.519084 |       -54.0098 |                      0 |         -0.798586 |
| p_e+0.000_v+0.010_p0.46_o4.2 |      0     |    0.01  |             0.46 |        4.2 |            -0.03 |     262 |    136 |  -9.62108 | 809.579 | -0.011884   |   0.519084 |       -54.0098 |                      0 |         -0.798586 |
| p_e+0.000_v+0.010_p0.46_o5.5 |      0     |    0.01  |             0.46 |        5.5 |            -0.03 |     262 |    136 |  -9.62108 | 809.579 | -0.011884   |   0.519084 |       -54.0098 |                      0 |         -0.798586 |
| p_e+0.005_v+0.010_p0.46_o3.2 |      0.005 |    0.01  |             0.46 |        3.2 |            -0.03 |     262 |    136 |  -9.62108 | 809.579 | -0.011884   |   0.519084 |       -54.0098 |                      0 |         -0.798586 |
| p_e+0.005_v+0.010_p0.46_o4.2 |      0.005 |    0.01  |             0.46 |        4.2 |            -0.03 |     262 |    136 |  -9.62108 | 809.579 | -0.011884   |   0.519084 |       -54.0098 |                      0 |         -0.798586 |
| p_e+0.005_v+0.010_p0.46_o5.5 |      0.005 |    0.01  |             0.46 |        5.5 |            -0.03 |     262 |    136 |  -9.62108 | 809.579 | -0.011884   |   0.519084 |       -54.0098 |                      0 |         -0.798586 |
| p_e+0.000_v+0.005_p0.46_o3.2 |      0     |    0.005 |             0.46 |        3.2 |            -0.03 |     271 |    141 | -11.2312  | 824.166 | -0.0136274  |   0.520295 |       -54.0098 |                      0 |         -1.1688   |
| p_e+0.000_v+0.005_p0.46_o4.2 |      0     |    0.005 |             0.46 |        4.2 |            -0.03 |     271 |    141 | -11.2312  | 824.166 | -0.0136274  |   0.520295 |       -54.0098 |                      0 |         -1.1688   |
| p_e+0.000_v+0.005_p0.46_o5.5 |      0     |    0.005 |             0.46 |        5.5 |            -0.03 |     271 |    141 | -11.2312  | 824.166 | -0.0136274  |   0.520295 |       -54.0098 |                      0 |         -1.1688   |
| p_e+0.010_v+0.000_p0.46_o2.4 |      0.01  |    0     |             0.46 |        2.4 |            -0.03 |     236 |    124 |  -8.7905  | 730.64  | -0.0120312  |   0.525424 |       -61.9698 |                      0 |         -1.26159  |
| p_e+0.010_v+0.005_p0.46_o2.4 |      0.01  |    0.005 |             0.46 |        2.4 |            -0.03 |     236 |    124 |  -8.7905  | 730.64  | -0.0120312  |   0.525424 |       -61.9698 |                      0 |         -1.26159  |
| p_e+0.010_v+0.010_p0.46_o2.4 |      0.01  |    0.01  |             0.46 |        2.4 |            -0.03 |     236 |    124 |  -8.7905  | 730.64  | -0.0120312  |   0.525424 |       -61.9698 |                      0 |         -1.26159  |
| p_e+0.010_v+0.015_p0.46_o2.4 |      0.01  |    0.015 |             0.46 |        2.4 |            -0.03 |     236 |    124 |  -8.7905  | 730.64  | -0.0120312  |   0.525424 |       -61.9698 |                      0 |         -1.26159  |
| p_e+0.005_v+0.000_p0.46_o2.4 |      0.005 |    0     |             0.46 |        2.4 |            -0.03 |     250 |    132 |  -9.84137 | 754.518 | -0.0130433  |   0.528    |       -61.9698 |                      0 |         -1.27812  |
| p_e+0.005_v+0.005_p0.46_o2.4 |      0.005 |    0.005 |             0.46 |        2.4 |            -0.03 |     250 |    132 |  -9.84137 | 754.518 | -0.0130433  |   0.528    |       -61.9698 |                      0 |         -1.27812  |
| p_e+0.000_v+0.010_p0.46_o2.4 |      0     |    0.01  |             0.46 |        2.4 |            -0.03 |     247 |    130 | -10.1811  | 749.579 | -0.0135824  |   0.526316 |       -61.9698 |                      0 |         -1.42179  |
| p_e+0.005_v+0.010_p0.46_o2.4 |      0.005 |    0.01  |             0.46 |        2.4 |            -0.03 |     247 |    130 | -10.1811  | 749.579 | -0.0135824  |   0.526316 |       -61.9698 |                      0 |         -1.42179  |
| p_e+0.000_v+0.015_p0.46_o3.2 |      0     |    0.015 |             0.46 |        3.2 |            -0.03 |     255 |    131 | -12.4042  | 797.7   | -0.0155499  |   0.513725 |       -54.0098 |                      0 |         -1.5168   |
| p_e+0.000_v+0.015_p0.46_o4.2 |      0     |    0.015 |             0.46 |        4.2 |            -0.03 |     255 |    131 | -12.4042  | 797.7   | -0.0155499  |   0.513725 |       -54.0098 |                      0 |         -1.5168   |
| p_e+0.000_v+0.015_p0.46_o5.5 |      0     |    0.015 |             0.46 |        5.5 |            -0.03 |     255 |    131 | -12.4042  | 797.7   | -0.0155499  |   0.513725 |       -54.0098 |                      0 |         -1.5168   |
| p_e+0.005_v+0.015_p0.46_o3.2 |      0.005 |    0.015 |             0.46 |        3.2 |            -0.03 |     255 |    131 | -12.4042  | 797.7   | -0.0155499  |   0.513725 |       -54.0098 |                      0 |         -1.5168   |
| p_e+0.005_v+0.015_p0.46_o4.2 |      0.005 |    0.015 |             0.46 |        4.2 |            -0.03 |     255 |    131 | -12.4042  | 797.7   | -0.0155499  |   0.513725 |       -54.0098 |                      0 |         -1.5168   |
| p_e+0.005_v+0.015_p0.46_o5.5 |      0.005 |    0.015 |             0.46 |        5.5 |            -0.03 |     255 |    131 | -12.4042  | 797.7   | -0.0155499  |   0.513725 |       -54.0098 |                      0 |         -1.5168   |
| p_e+0.000_v+0.005_p0.46_o2.4 |      0     |    0.005 |             0.46 |        2.4 |            -0.03 |     256 |    135 | -11.7912  | 764.166 | -0.0154302  |   0.527344 |       -61.9698 |                      0 |         -1.75954  |
| p_e+0.015_v+0.000_p0.46_o3.2 |      0.015 |    0     |             0.46 |        3.2 |            -0.03 |     238 |    121 | -12.9915  | 766.351 | -0.0169524  |   0.508403 |       -54.0098 |                      0 |         -1.92382  |
| p_e+0.015_v+0.000_p0.46_o4.2 |      0.015 |    0     |             0.46 |        4.2 |            -0.03 |     238 |    121 | -12.9915  | 766.351 | -0.0169524  |   0.508403 |       -54.0098 |                      0 |         -1.92382  |
| p_e+0.015_v+0.000_p0.46_o5.5 |      0.015 |    0     |             0.46 |        5.5 |            -0.03 |     238 |    121 | -12.9915  | 766.351 | -0.0169524  |   0.508403 |       -54.0098 |                      0 |         -1.92382  |
| p_e+0.015_v+0.005_p0.46_o3.2 |      0.015 |    0.005 |             0.46 |        3.2 |            -0.03 |     238 |    121 | -12.9915  | 766.351 | -0.0169524  |   0.508403 |       -54.0098 |                      0 |         -1.92382  |
| p_e+0.015_v+0.005_p0.46_o4.2 |      0.015 |    0.005 |             0.46 |        4.2 |            -0.03 |     238 |    121 | -12.9915  | 766.351 | -0.0169524  |   0.508403 |       -54.0098 |                      0 |         -1.92382  |
| p_e+0.015_v+0.005_p0.46_o5.5 |      0.015 |    0.005 |             0.46 |        5.5 |            -0.03 |     238 |    121 | -12.9915  | 766.351 | -0.0169524  |   0.508403 |       -54.0098 |                      0 |         -1.92382  |
| p_e+0.015_v+0.010_p0.46_o3.2 |      0.015 |    0.01  |             0.46 |        3.2 |            -0.03 |     238 |    121 | -12.9915  | 766.351 | -0.0169524  |   0.508403 |       -54.0098 |                      0 |         -1.92382  |
| p_e+0.015_v+0.010_p0.46_o4.2 |      0.015 |    0.01  |             0.46 |        4.2 |            -0.03 |     238 |    121 | -12.9915  | 766.351 | -0.0169524  |   0.508403 |       -54.0098 |                      0 |         -1.92382  |
| p_e+0.015_v+0.010_p0.46_o5.5 |      0.015 |    0.01  |             0.46 |        5.5 |            -0.03 |     238 |    121 | -12.9915  | 766.351 | -0.0169524  |   0.508403 |       -54.0098 |                      0 |         -1.92382  |
| p_e+0.015_v+0.015_p0.46_o3.2 |      0.015 |    0.015 |             0.46 |        3.2 |            -0.03 |     238 |    121 | -12.9915  | 766.351 | -0.0169524  |   0.508403 |       -54.0098 |                      0 |         -1.92382  |
| p_e+0.015_v+0.015_p0.46_o4.2 |      0.015 |    0.015 |             0.46 |        4.2 |            -0.03 |     238 |    121 | -12.9915  | 766.351 | -0.0169524  |   0.508403 |       -54.0098 |                      0 |         -1.92382  |
| p_e+0.015_v+0.015_p0.46_o5.5 |      0.015 |    0.015 |             0.46 |        5.5 |            -0.03 |     238 |    121 | -12.9915  | 766.351 | -0.0169524  |   0.508403 |       -54.0098 |                      0 |         -1.92382  |
| p_e+0.000_v+0.015_p0.46_o2.4 |      0     |    0.015 |             0.46 |        2.4 |            -0.03 |     240 |    125 | -12.9642  | 737.7   | -0.0175737  |   0.520833 |       -61.9698 |                      0 |         -2.28406  |
| p_e+0.005_v+0.015_p0.46_o2.4 |      0.005 |    0.015 |             0.46 |        2.4 |            -0.03 |     240 |    125 | -12.9642  | 737.7   | -0.0175737  |   0.520833 |       -61.9698 |                      0 |         -2.28406  |
| p_e+0.010_v+0.000_p0.42_o2.4 |      0.01  |    0     |             0.42 |        2.4 |            -0.03 |     240 |    125 | -13.5077  | 740.313 | -0.018246   |   0.520833 |       -61.9698 |                      0 |         -2.41908  |
| p_e+0.010_v+0.005_p0.42_o2.4 |      0.01  |    0.005 |             0.42 |        2.4 |            -0.03 |     240 |    125 | -13.5077  | 740.313 | -0.018246   |   0.520833 |       -61.9698 |                      0 |         -2.41908  |
| p_e+0.010_v+0.010_p0.42_o2.4 |      0.01  |    0.01  |             0.42 |        2.4 |            -0.03 |     240 |    125 | -13.5077  | 740.313 | -0.018246   |   0.520833 |       -61.9698 |                      0 |         -2.41908  |
| p_e+0.010_v+0.015_p0.42_o2.4 |      0.01  |    0.015 |             0.42 |        2.4 |            -0.03 |     240 |    125 | -13.5077  | 740.313 | -0.018246   |   0.520833 |       -61.9698 |                      0 |         -2.41908  |
| p_e+0.005_v+0.000_p0.42_o2.4 |      0.005 |    0     |             0.42 |        2.4 |            -0.03 |     254 |    133 | -14.5586  | 764.19  | -0.019051   |   0.523622 |       -61.9698 |                      0 |         -2.47077  |
| p_e+0.005_v+0.005_p0.42_o2.4 |      0.005 |    0.005 |             0.42 |        2.4 |            -0.03 |     254 |    133 | -14.5586  | 764.19  | -0.019051   |   0.523622 |       -61.9698 |                      0 |         -2.47077  |
| p_e+0.000_v+0.010_p0.42_o2.4 |      0     |    0.01  |             0.42 |        2.4 |            -0.03 |     251 |    131 | -14.8983  | 759.252 | -0.0196223  |   0.521912 |       -61.9698 |                      0 |         -2.5733   |
| p_e+0.005_v+0.010_p0.42_o2.4 |      0.005 |    0.01  |             0.42 |        2.4 |            -0.03 |     251 |    131 | -14.8983  | 759.252 | -0.0196223  |   0.521912 |       -61.9698 |                      0 |         -2.5733   |
| p_e+0.015_v+0.000_p0.46_o2.4 |      0.015 |    0     |             0.46 |        2.4 |            -0.03 |     223 |    115 | -13.5515  | 706.351 | -0.0191852  |   0.515695 |       -61.9698 |                      0 |         -2.79116  |
| p_e+0.015_v+0.005_p0.46_o2.4 |      0.015 |    0.005 |             0.46 |        2.4 |            -0.03 |     223 |    115 | -13.5515  | 706.351 | -0.0191852  |   0.515695 |       -61.9698 |                      0 |         -2.79116  |
| p_e+0.015_v+0.010_p0.46_o2.4 |      0.015 |    0.01  |             0.46 |        2.4 |            -0.03 |     223 |    115 | -13.5515  | 706.351 | -0.0191852  |   0.515695 |       -61.9698 |                      0 |         -2.79116  |
| p_e+0.015_v+0.015_p0.46_o2.4 |      0.015 |    0.015 |             0.46 |        2.4 |            -0.03 |     223 |    115 | -13.5515  | 706.351 | -0.0191852  |   0.515695 |       -61.9698 |                      0 |         -2.79116  |
| p_e+0.000_v+0.005_p0.42_o2.4 |      0     |    0.005 |             0.42 |        2.4 |            -0.03 |     260 |    136 | -16.5084  | 773.838 | -0.0213332  |   0.523077 |       -61.9698 |                      0 |         -2.93962  |
| p_e+0.000_v+0.000_p0.46_o3.2 |      0     |    0     |             0.46 |        3.2 |            -0.03 |     281 |    144 | -19.0337  | 839.594 | -0.0226702  |   0.512456 |       -54.0098 |                      0 |         -3.03419  |
| p_e+0.000_v+0.000_p0.46_o4.2 |      0     |    0     |             0.46 |        4.2 |            -0.03 |     281 |    144 | -19.0337  | 839.594 | -0.0226702  |   0.512456 |       -54.0098 |                      0 |         -3.03419  |
| p_e+0.000_v+0.000_p0.46_o5.5 |      0     |    0     |             0.46 |        5.5 |            -0.03 |     281 |    144 | -19.0337  | 839.594 | -0.0226702  |   0.512456 |       -54.0098 |                      0 |         -3.03419  |
| p_e+0.000_v+0.015_p0.42_o2.4 |      0     |    0.015 |             0.42 |        2.4 |            -0.03 |     244 |    126 | -17.6814  | 747.373 | -0.023658   |   0.516393 |       -61.9698 |                      0 |         -3.42589  |
| p_e+0.005_v+0.015_p0.42_o2.4 |      0.005 |    0.015 |             0.42 |        2.4 |            -0.03 |     244 |    126 | -17.6814  | 747.373 | -0.023658   |   0.516393 |       -61.9698 |                      0 |         -3.42589  |
| p_e+0.000_v+0.000_p0.46_o2.4 |      0     |    0     |             0.46 |        2.4 |            -0.03 |     266 |    138 | -19.5937  | 779.594 | -0.0251332  |   0.518797 |       -61.9698 |                      0 |         -3.70416  |
| p_e+0.010_v+0.000_p0.42_o3.2 |      0.01  |    0     |             0.42 |        3.2 |            -0.03 |     260 |    132 | -21.5401  | 818.103 | -0.0263294  |   0.507692 |       -59.6458 |                      0 |         -3.94937  |
| p_e+0.010_v+0.000_p0.42_o4.2 |      0.01  |    0     |             0.42 |        4.2 |            -0.03 |     260 |    132 | -21.5401  | 818.103 | -0.0263294  |   0.507692 |       -59.6458 |                      0 |         -3.94937  |
| p_e+0.010_v+0.000_p0.42_o5.5 |      0.01  |    0     |             0.42 |        5.5 |            -0.03 |     260 |    132 | -21.5401  | 818.103 | -0.0263294  |   0.507692 |       -59.6458 |                      0 |         -3.94937  |
| p_e+0.010_v+0.005_p0.42_o3.2 |      0.01  |    0.005 |             0.42 |        3.2 |            -0.03 |     260 |    132 | -21.5401  | 818.103 | -0.0263294  |   0.507692 |       -59.6458 |                      0 |         -3.94937  |
| p_e+0.010_v+0.005_p0.42_o4.2 |      0.01  |    0.005 |             0.42 |        4.2 |            -0.03 |     260 |    132 | -21.5401  | 818.103 | -0.0263294  |   0.507692 |       -59.6458 |                      0 |         -3.94937  |
| p_e+0.010_v+0.005_p0.42_o5.5 |      0.01  |    0.005 |             0.42 |        5.5 |            -0.03 |     260 |    132 | -21.5401  | 818.103 | -0.0263294  |   0.507692 |       -59.6458 |                      0 |         -3.94937  |
| p_e+0.010_v+0.010_p0.42_o3.2 |      0.01  |    0.01  |             0.42 |        3.2 |            -0.03 |     260 |    132 | -21.5401  | 818.103 | -0.0263294  |   0.507692 |       -59.6458 |                      0 |         -3.94937  |
| p_e+0.010_v+0.010_p0.42_o4.2 |      0.01  |    0.01  |             0.42 |        4.2 |            -0.03 |     260 |    132 | -21.5401  | 818.103 | -0.0263294  |   0.507692 |       -59.6458 |                      0 |         -3.94937  |
| p_e+0.010_v+0.010_p0.42_o5.5 |      0.01  |    0.01  |             0.42 |        5.5 |            -0.03 |     260 |    132 | -21.5401  | 818.103 | -0.0263294  |   0.507692 |       -59.6458 |                      0 |         -3.94937  |
| p_e+0.010_v+0.015_p0.42_o3.2 |      0.01  |    0.015 |             0.42 |        3.2 |            -0.03 |     260 |    132 | -21.5401  | 818.103 | -0.0263294  |   0.507692 |       -59.6458 |                      0 |         -3.94937  |
| p_e+0.010_v+0.015_p0.42_o4.2 |      0.01  |    0.015 |             0.42 |        4.2 |            -0.03 |     260 |    132 | -21.5401  | 818.103 | -0.0263294  |   0.507692 |       -59.6458 |                      0 |         -3.94937  |
| p_e+0.010_v+0.015_p0.42_o5.5 |      0.01  |    0.015 |             0.42 |        5.5 |            -0.03 |     260 |    132 | -21.5401  | 818.103 | -0.0263294  |   0.507692 |       -59.6458 |                      0 |         -3.94937  |
| p_e+0.015_v+0.000_p0.42_o2.4 |      0.015 |    0     |             0.42 |        2.4 |            -0.03 |     227 |    116 | -18.2687  | 716.024 | -0.0255141  |   0.511013 |       -61.9698 |                      0 |         -3.96235  |
| p_e+0.015_v+0.005_p0.42_o2.4 |      0.015 |    0.005 |             0.42 |        2.4 |            -0.03 |     227 |    116 | -18.2687  | 716.024 | -0.0255141  |   0.511013 |       -61.9698 |                      0 |         -3.96235  |
| p_e+0.015_v+0.010_p0.42_o2.4 |      0.015 |    0.01  |             0.42 |        2.4 |            -0.03 |     227 |    116 | -18.2687  | 716.024 | -0.0255141  |   0.511013 |       -61.9698 |                      0 |         -3.96235  |
| p_e+0.015_v+0.015_p0.42_o2.4 |      0.015 |    0.015 |             0.42 |        2.4 |            -0.03 |     227 |    116 | -18.2687  | 716.024 | -0.0255141  |   0.511013 |       -61.9698 |                      0 |         -3.96235  |
| under_sharp                  |      0.005 |    0.005 |             0.46 |        4.8 |             0    |       0 |      0 |   0       |   0     |  0          |   0        |         0      |                      0 |         -4        |
| under_value                  |      0.01  |    0.01  |             0.44 |        5.5 |             0    |       0 |      0 |   0       |   0     |  0          |   0        |         0      |                      0 |         -4        |
| p_e+0.005_v+0.000_p0.42_o3.2 |      0.005 |    0     |             0.42 |        3.2 |            -0.03 |     274 |    140 | -22.591   | 841.981 | -0.0268308  |   0.510949 |       -59.6458 |                      0 |         -4.11463  |
| p_e+0.005_v+0.000_p0.42_o4.2 |      0.005 |    0     |             0.42 |        4.2 |            -0.03 |     274 |    140 | -22.591   | 841.981 | -0.0268308  |   0.510949 |       -59.6458 |                      0 |         -4.11463  |
| p_e+0.005_v+0.000_p0.42_o5.5 |      0.005 |    0     |             0.42 |        5.5 |            -0.03 |     274 |    140 | -22.591   | 841.981 | -0.0268308  |   0.510949 |       -59.6458 |                      0 |         -4.11463  |
| p_e+0.005_v+0.005_p0.42_o3.2 |      0.005 |    0.005 |             0.42 |        3.2 |            -0.03 |     274 |    140 | -22.591   | 841.981 | -0.0268308  |   0.510949 |       -59.6458 |                      0 |         -4.11463  |
| p_e+0.005_v+0.005_p0.42_o4.2 |      0.005 |    0.005 |             0.42 |        4.2 |            -0.03 |     274 |    140 | -22.591   | 841.981 | -0.0268308  |   0.510949 |       -59.6458 |                      0 |         -4.11463  |
| p_e+0.005_v+0.005_p0.42_o5.5 |      0.005 |    0.005 |             0.42 |        5.5 |            -0.03 |     274 |    140 | -22.591   | 841.981 | -0.0268308  |   0.510949 |       -59.6458 |                      0 |         -4.11463  |
| p_e+0.000_v+0.010_p0.42_o3.2 |      0     |    0.01  |             0.42 |        3.2 |            -0.03 |     271 |    138 | -22.9307  | 837.043 | -0.0273949  |   0.509225 |       -59.6458 |                      0 |         -4.21629  |
| p_e+0.000_v+0.010_p0.42_o4.2 |      0     |    0.01  |             0.42 |        4.2 |            -0.03 |     271 |    138 | -22.9307  | 837.043 | -0.0273949  |   0.509225 |       -59.6458 |                      0 |         -4.21629  |
| p_e+0.000_v+0.010_p0.42_o5.5 |      0     |    0.01  |             0.42 |        5.5 |            -0.03 |     271 |    138 | -22.9307  | 837.043 | -0.0273949  |   0.509225 |       -59.6458 |                      0 |         -4.21629  |
| p_e+0.005_v+0.010_p0.42_o3.2 |      0.005 |    0.01  |             0.42 |        3.2 |            -0.03 |     271 |    138 | -22.9307  | 837.043 | -0.0273949  |   0.509225 |       -59.6458 |                      0 |         -4.21629  |
| p_e+0.005_v+0.010_p0.42_o4.2 |      0.005 |    0.01  |             0.42 |        4.2 |            -0.03 |     271 |    138 | -22.9307  | 837.043 | -0.0273949  |   0.509225 |       -59.6458 |                      0 |         -4.21629  |
| p_e+0.005_v+0.010_p0.42_o5.5 |      0.005 |    0.01  |             0.42 |        5.5 |            -0.03 |     271 |    138 | -22.9307  | 837.043 | -0.0273949  |   0.509225 |       -59.6458 |                      0 |         -4.21629  |
| p_e+0.000_v+0.000_p0.42_o2.4 |      0     |    0     |             0.42 |        2.4 |            -0.03 |     271 |    140 | -22.4171  | 790.807 | -0.0283471  |   0.516605 |       -61.9698 |                      0 |         -4.37215  |
| p_e+0.000_v+0.005_p0.42_o3.2 |      0     |    0.005 |             0.42 |        3.2 |            -0.03 |     280 |    143 | -24.5409  | 851.629 | -0.0288164  |   0.510714 |       -59.6458 |                      0 |         -4.54789  |
| p_e+0.000_v+0.005_p0.42_o4.2 |      0     |    0.005 |             0.42 |        4.2 |            -0.03 |     280 |    143 | -24.5409  | 851.629 | -0.0288164  |   0.510714 |       -59.6458 |                      0 |         -4.54789  |
| p_e+0.000_v+0.005_p0.42_o5.5 |      0     |    0.005 |             0.42 |        5.5 |            -0.03 |     280 |    143 | -24.5409  | 851.629 | -0.0288164  |   0.510714 |       -59.6458 |                      0 |         -4.54789  |
| p_e+0.000_v+0.015_p0.42_o3.2 |      0     |    0.015 |             0.42 |        3.2 |            -0.03 |     264 |    133 | -25.7138  | 825.164 | -0.0311621  |   0.503788 |       -59.6458 |                      0 |         -4.94666  |
| p_e+0.000_v+0.015_p0.42_o4.2 |      0     |    0.015 |             0.42 |        4.2 |            -0.03 |     264 |    133 | -25.7138  | 825.164 | -0.0311621  |   0.503788 |       -59.6458 |                      0 |         -4.94666  |
| p_e+0.000_v+0.015_p0.42_o5.5 |      0     |    0.015 |             0.42 |        5.5 |            -0.03 |     264 |    133 | -25.7138  | 825.164 | -0.0311621  |   0.503788 |       -59.6458 |                      0 |         -4.94666  |
| p_e+0.005_v+0.015_p0.42_o3.2 |      0.005 |    0.015 |             0.42 |        3.2 |            -0.03 |     264 |    133 | -25.7138  | 825.164 | -0.0311621  |   0.503788 |       -59.6458 |                      0 |         -4.94666  |
| p_e+0.005_v+0.015_p0.42_o4.2 |      0.005 |    0.015 |             0.42 |        4.2 |            -0.03 |     264 |    133 | -25.7138  | 825.164 | -0.0311621  |   0.503788 |       -59.6458 |                      0 |         -4.94666  |
| p_e+0.005_v+0.015_p0.42_o5.5 |      0.005 |    0.015 |             0.42 |        5.5 |            -0.03 |     264 |    133 | -25.7138  | 825.164 | -0.0311621  |   0.503788 |       -59.6458 |                      0 |         -4.94666  |
| p_e+0.015_v+0.000_p0.42_o3.2 |      0.015 |    0     |             0.42 |        3.2 |            -0.03 |     247 |    123 | -26.3011  | 793.814 | -0.0331325  |   0.497976 |       -59.6458 |                      0 |         -5.28685  |
| p_e+0.015_v+0.000_p0.42_o4.2 |      0.015 |    0     |             0.42 |        4.2 |            -0.03 |     247 |    123 | -26.3011  | 793.814 | -0.0331325  |   0.497976 |       -59.6458 |                      0 |         -5.28685  |
| p_e+0.015_v+0.000_p0.42_o5.5 |      0.015 |    0     |             0.42 |        5.5 |            -0.03 |     247 |    123 | -26.3011  | 793.814 | -0.0331325  |   0.497976 |       -59.6458 |                      0 |         -5.28685  |
| p_e+0.015_v+0.005_p0.42_o3.2 |      0.015 |    0.005 |             0.42 |        3.2 |            -0.03 |     247 |    123 | -26.3011  | 793.814 | -0.0331325  |   0.497976 |       -59.6458 |                      0 |         -5.28685  |
| p_e+0.015_v+0.005_p0.42_o4.2 |      0.015 |    0.005 |             0.42 |        4.2 |            -0.03 |     247 |    123 | -26.3011  | 793.814 | -0.0331325  |   0.497976 |       -59.6458 |                      0 |         -5.28685  |
| p_e+0.015_v+0.005_p0.42_o5.5 |      0.015 |    0.005 |             0.42 |        5.5 |            -0.03 |     247 |    123 | -26.3011  | 793.814 | -0.0331325  |   0.497976 |       -59.6458 |                      0 |         -5.28685  |
| p_e+0.015_v+0.010_p0.42_o3.2 |      0.015 |    0.01  |             0.42 |        3.2 |            -0.03 |     247 |    123 | -26.3011  | 793.814 | -0.0331325  |   0.497976 |       -59.6458 |                      0 |         -5.28685  |
| p_e+0.015_v+0.010_p0.42_o4.2 |      0.015 |    0.01  |             0.42 |        4.2 |            -0.03 |     247 |    123 | -26.3011  | 793.814 | -0.0331325  |   0.497976 |       -59.6458 |                      0 |         -5.28685  |
| p_e+0.015_v+0.010_p0.42_o5.5 |      0.015 |    0.01  |             0.42 |        5.5 |            -0.03 |     247 |    123 | -26.3011  | 793.814 | -0.0331325  |   0.497976 |       -59.6458 |                      0 |         -5.28685  |
| p_e+0.015_v+0.015_p0.42_o3.2 |      0.015 |    0.015 |             0.42 |        3.2 |            -0.03 |     247 |    123 | -26.3011  | 793.814 | -0.0331325  |   0.497976 |       -59.6458 |                      0 |         -5.28685  |
| p_e+0.015_v+0.015_p0.42_o4.2 |      0.015 |    0.015 |             0.42 |        4.2 |            -0.03 |     247 |    123 | -26.3011  | 793.814 | -0.0331325  |   0.497976 |       -59.6458 |                      0 |         -5.28685  |
| p_e+0.015_v+0.015_p0.42_o5.5 |      0.015 |    0.015 |             0.42 |        5.5 |            -0.03 |     247 |    123 | -26.3011  | 793.814 | -0.0331325  |   0.497976 |       -59.6458 |                      0 |         -5.28685  |
| wide_capture                 |      0     |    0     |             0.4  |        5.5 |            -0.05 |     294 |    148 | -28.5782  | 878.486 | -0.0325312  |   0.503401 |       -60.8461 |                      0 |         -5.4454   |
| p_e+0.000_v+0.000_p0.42_o3.2 |      0     |    0     |             0.42 |        3.2 |            -0.03 |     291 |    147 | -30.4495  | 868.598 | -0.0350559  |   0.505155 |       -59.6458 |                      0 |         -5.88749  |
| p_e+0.000_v+0.000_p0.42_o4.2 |      0     |    0     |             0.42 |        4.2 |            -0.03 |     291 |    147 | -30.4495  | 868.598 | -0.0350559  |   0.505155 |       -59.6458 |                      0 |         -5.88749  |
| p_e+0.000_v+0.000_p0.42_o5.5 |      0     |    0     |             0.42 |        5.5 |            -0.03 |     291 |    147 | -30.4495  | 868.598 | -0.0350559  |   0.505155 |       -59.6458 |                      0 |         -5.88749  |
```

---

## Archivo: `src/betbotpro/data/__init__.py`

```python

```

---

## Archivo: `src/betbotpro/data/betfair_auth.py`

```python
from __future__ import annotations

import os
from pathlib import Path

import requests
from dotenv import load_dotenv


load_dotenv(Path(".env"))


class BetfairSession:
    def __init__(self, app_key: str, session_token: str, betting_url: str):
        self.app_key = app_key
        self.session_token = session_token
        self.betting_url = betting_url.rstrip("/")

    @property
    def headers(self) -> dict:
        return {
            "X-Application": self.app_key,
            "X-Authentication": self.session_token,
            "Content-Type": "application/json",
            "Accept": "application/json",
        }


def get_env_required(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Falta variable de entorno requerida: {name}")
    return value


def _get_betfair_jurisdiction() -> str:
    jurisdiction = (
        os.getenv("BETFAIR_JURISDICTION")
        or os.getenv("BETFAIR_COUNTRY")
        or "es"
    )
    return jurisdiction.strip().lower()


def _default_login_url_for_jurisdiction(jurisdiction: str) -> str:
    if jurisdiction == "es":
        return "https://identitysso.betfair.es/api/login"
    return "https://identitysso.betfair.com/api/login"


def _default_betting_url_for_jurisdiction(jurisdiction: str) -> str:
    if jurisdiction == "es":
        return "https://api.betfair.com/exchange/betting/rest/v1.0"
    return "https://api.betfair.com/exchange/betting/rest/v1.0"


def login_betfair() -> BetfairSession:
    app_key = get_env_required("BETFAIR_APP_KEY")
    username = get_env_required("BETFAIR_USERNAME")
    password = get_env_required("BETFAIR_PASSWORD")

    jurisdiction = _get_betfair_jurisdiction()

    login_url = os.getenv("BETFAIR_LOGIN_URL")
    if not login_url:
        login_url = _default_login_url_for_jurisdiction(jurisdiction)

    betting_url = os.getenv("BETFAIR_BETTING_URL")
    if not betting_url:
        betting_url = _default_betting_url_for_jurisdiction(jurisdiction)

    resp = requests.post(
        login_url,
        data={"username": username, "password": password},
        headers={
            "X-Application": app_key,
            "Accept": "application/json",
            "Content-Type": "application/x-www-form-urlencoded",
        },
        timeout=30,
    )
    resp.raise_for_status()

    data = resp.json()

    status = data.get("status") or data.get("loginStatus")
    if status != "SUCCESS":
        raise RuntimeError(
            f"Login Betfair falló: {data} | jurisdiction={jurisdiction} | login_url={login_url}"
        )

    token = data.get("token") or data.get("sessionToken")
    if not token:
        raise RuntimeError(f"Betfair no devolvió token de sesión: {data}")

    return BetfairSession(
        app_key=app_key,
        session_token=token,
        betting_url=betting_url,
    )
```

---

## Archivo: `src/betbotpro/data/betfair_books.py`

```python
"""Betfair listMarketBook adapter. TODO."""

```

---

## Archivo: `src/betbotpro/data/betfair_catalogue.py`

```python
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Iterable

import pandas as pd
import requests

from betbotpro.data.betfair_auth import BetfairSession


SUPPORTED_MARKET_TYPES = [
    "OVER_UNDER_25",
    "OVER_UNDER_35",
    "OVER_UNDER_45",
    "MATCH_ODDS",
    "DRAW_NO_BET",
    "BOTH_TEAMS_TO_SCORE",
]


def _post_betting(session: BetfairSession, method: str, payload: dict) -> list | dict:
    url = f"{session.betting_url}/{method}/"
    resp = requests.post(url, json=payload, headers=session.headers, timeout=30)
    resp.raise_for_status()
    return resp.json()


def _safe_post_betting(session: BetfairSession, method: str, payload: dict):
    try:
        return _post_betting(session, method, payload)
    except requests.HTTPError as exc:
        response_text = ""
        status_code = None
        try:
            status_code = exc.response.status_code
            response_text = exc.response.text
        except Exception:
            pass
        return {
            "__http_error__": True,
            "status_code": status_code,
            "response_text": response_text,
            "payload": payload,
        }


def _is_too_much_data_error(data: object) -> bool:
    if not isinstance(data, dict):
        return False
    if not data.get("__http_error__"):
        return False
    text = str(data.get("response_text", ""))
    return "TOO_MUCH_DATA" in text


def _build_catalogue_payload(
    start_time: datetime,
    end_time: datetime,
    max_results: int,
    use_market_type_filter: bool,
) -> dict:
    filter_obj = {
        "eventTypeIds": ["1"],  # Soccer
        "marketStartTime": {
            "from": start_time.isoformat().replace("+00:00", "Z"),
            "to": end_time.isoformat().replace("+00:00", "Z"),
        },
    }

    if use_market_type_filter:
        filter_obj["marketTypeCodes"] = SUPPORTED_MARKET_TYPES

    return {
        "filter": filter_obj,
        "marketProjection": [
            "EVENT",
            "COMPETITION",
            "RUNNER_DESCRIPTION",
            "MARKET_START_TIME",
            "MARKET_DESCRIPTION",
        ],
        "sort": "FIRST_TO_START",
        "maxResults": str(max_results),
        "locale": "en",
    }


def _fetch_catalogue_window(
    session: BetfairSession,
    start_time: datetime,
    end_time: datetime,
    max_results: int,
    use_market_type_filter: bool,
    min_window_minutes: int = 60,
) -> list[dict]:
    payload = _build_catalogue_payload(
        start_time=start_time,
        end_time=end_time,
        max_results=max_results,
        use_market_type_filter=use_market_type_filter,
    )

    data = _safe_post_betting(session, "listMarketCatalogue", payload)

    # Primer fallback: quitar marketTypeCodes si esa variante falla
    if isinstance(data, dict) and data.get("__http_error__") and use_market_type_filter:
        payload_no_type = _build_catalogue_payload(
            start_time=start_time,
            end_time=end_time,
            max_results=max_results,
            use_market_type_filter=False,
        )
        data = _safe_post_betting(session, "listMarketCatalogue", payload_no_type)

    # Si sigue siendo TOO_MUCH_DATA, partir la ventana por la mitad
    if _is_too_much_data_error(data):
        window_minutes = int((end_time - start_time).total_seconds() // 60)
        if window_minutes <= min_window_minutes:
            raise RuntimeError(
                "Betfair listMarketCatalogue devolvió TOO_MUCH_DATA incluso con "
                f"ventana mínima de {window_minutes} minutos. "
                f"response={data.get('response_text')}"
            )

        midpoint = start_time + (end_time - start_time) / 2
        left = _fetch_catalogue_window(
            session=session,
            start_time=start_time,
            end_time=midpoint,
            max_results=max_results,
            use_market_type_filter=use_market_type_filter,
            min_window_minutes=min_window_minutes,
        )
        right = _fetch_catalogue_window(
            session=session,
            start_time=midpoint,
            end_time=end_time,
            max_results=max_results,
            use_market_type_filter=use_market_type_filter,
            min_window_minutes=min_window_minutes,
        )
        return left + right

    if isinstance(data, dict) and data.get("__http_error__"):
        raise RuntimeError(
            "Betfair listMarketCatalogue falló. "
            f"status={data.get('status_code')} "
            f"response={data.get('response_text')}"
        )

    if not data:
        return []

    if not isinstance(data, list):
        raise RuntimeError(f"Respuesta inesperada de listMarketCatalogue: {data}")

    return data


def fetch_market_catalogue(
    session: BetfairSession,
    hours_ahead: int = 168,
    max_results: int = 1000,
    use_market_type_filter: bool = True,
) -> pd.DataFrame:
    now = datetime.now(timezone.utc)
    to_time = now + timedelta(hours=hours_ahead)

    raw_markets = _fetch_catalogue_window(
        session=session,
        start_time=now,
        end_time=to_time,
        max_results=max_results,
        use_market_type_filter=use_market_type_filter,
        min_window_minutes=60,
    )

    rows = []
    for m in raw_markets:
        event = m.get("event") or {}
        competition = m.get("competition") or {}
        runners = m.get("runners") or []
        description = m.get("description") or {}

        market_type = description.get("marketType")
        if market_type not in SUPPORTED_MARKET_TYPES:
            continue

        rows.append(
            {
                "betfair_market_id": m.get("marketId"),
                "betfair_market_type": market_type,
                "market_name": m.get("marketName"),
                "market_start_time": m.get("marketStartTime"),
                "event_id": event.get("id"),
                "event_name": event.get("name"),
                "competition_id": competition.get("id"),
                "competition_name": competition.get("name"),
                "runners_json": runners,
            }
        )

    df = pd.DataFrame(rows)
    if df.empty:
        return df

    return (
        df.drop_duplicates(subset=["betfair_market_id"])
        .sort_values(["market_start_time", "betfair_market_id"], ascending=[True, True])
        .reset_index(drop=True)
    )


def fetch_market_types_diagnostic(
    session: BetfairSession,
    hours_ahead: int = 168,
) -> pd.DataFrame:
    now = datetime.now(timezone.utc)
    to_time = now + timedelta(hours=hours_ahead)

    payload = {
        "filter": {
            "eventTypeIds": ["1"],
            "marketStartTime": {
                "from": now.isoformat().replace("+00:00", "Z"),
                "to": to_time.isoformat().replace("+00:00", "Z"),
            },
        },
        "locale": "en",
    }

    data = _post_betting(session, "listMarketTypes", payload)
    if not data:
        return pd.DataFrame(columns=["market_type", "market_count"])

    rows = []
    for x in data:
        market_type = x.get("marketType") or x.get("marketTypeCode")
        market_count = x.get("marketCount")
        rows.append(
            {
                "market_type": market_type,
                "market_count": market_count,
            }
        )

    return pd.DataFrame(rows).sort_values("market_count", ascending=False).reset_index(drop=True)


def _chunked(values: Iterable[str], size: int):
    values = list(values)
    for i in range(0, len(values), size):
        yield values[i : i + size]


def fetch_market_books(session: BetfairSession, market_ids: list[str]) -> pd.DataFrame:
    if not market_ids:
        return pd.DataFrame()

    all_rows = []

    for chunk in _chunked(market_ids, 25):
        payload = {
            "marketIds": chunk,
            "priceProjection": {
                "priceData": ["EX_BEST_OFFERS"],
                "virtualise": True,
            },
            "orderProjection": "EXECUTABLE",
            "matchProjection": "ROLLED_UP_BY_PRICE",
        }

        data = _post_betting(session, "listMarketBook", payload)
        for book in data:
            for runner in book.get("runners", []) or []:
                ex = runner.get("ex") or {}
                atb = ex.get("availableToBack") or []
                atl = ex.get("availableToLay") or []
                best_back = atb[0]["price"] if atb else None
                best_lay = atl[0]["price"] if atl else None

                all_rows.append(
                    {
                        "betfair_market_id": book.get("marketId"),
                        "selection_id": runner.get("selectionId"),
                        "handicap": runner.get("handicap"),
                        "runner_status": runner.get("status"),
                        "best_back_price": best_back,
                        "best_lay_price": best_lay,
                    }
                )

    return pd.DataFrame(all_rows)
```

---

## Archivo: `src/betbotpro/data/betfair_exchange.py`

```python
"""v4 façade placeholder.

En v4 este módulo debe quedar como fachada ligera sobre:
- betfair_auth
- betfair_catalogue
- betfair_books
- competition_mapper
- betfair_normalize
- fixtures_repository
"""

```

---

## Archivo: `src/betbotpro/data/betfair_normalize.py`

```python
from __future__ import annotations

from pathlib import Path
import re
import unicodedata

import pandas as pd

from betbotpro.config import SETTINGS
from betbotpro.data.competition_mapper import canonical_competition_name
from betbotpro.models.calibrators import calibrate_market_probability, load_calibrators
from betbotpro.models.goals_poisson import load_goals_poisson_model, predict_market_probability
from betbotpro.models.match_odds_model import load_match_odds_model, predict_match_odds_probabilities


def _norm_name(text: str) -> str:
    text = str(text or "").strip().lower()
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _split_event_name(event_name: str) -> tuple[str, str]:
    if not event_name:
        return "Home", "Away"
    for sep in [" v ", " vs ", " @ "]:
        if sep in event_name:
            parts = event_name.split(sep, 1)
            return parts[0].strip(), parts[1].strip()
    return event_name.strip(), "Away"


def _runner_name_map(runners_json) -> dict:
    out = {}
    for r in runners_json or []:
        out[(r.get("selectionId"), r.get("handicap", 0.0))] = r.get("runnerName")
    return out


def _line_from_market_type(betfair_market_type: str):
    mapping = {"OVER_UNDER_15": 1.5, "OVER_UNDER_25": 2.5, "OVER_UNDER_35": 3.5, "OVER_UNDER_45": 4.5}
    return mapping.get(str(betfair_market_type))


def _market_id_from_row(betfair_market_type: str, runner_name: str, home_team: str, away_team: str) -> tuple[str | None, str | None, float | None, str | None]:
    mt = str(betfair_market_type)
    rn = str(runner_name or "").strip()
    if mt in {"OVER_UNDER_15", "OVER_UNDER_25", "OVER_UNDER_35", "OVER_UNDER_45"}:
        line = _line_from_market_type(mt)
        low = rn.lower()
        if low.startswith("over"):
            return f"goals_ou_over_{str(line).replace('.', '_')}", "goals_ou", line, "over"
        if low.startswith("under"):
            return f"goals_ou_under_{str(line).replace('.', '_')}", "goals_ou", line, "under"
    if mt == "MATCH_ODDS":
        if rn.lower() == "the draw":
            return "match_odds_draw", "match_odds", None, "draw"
        if _norm_name(rn) == _norm_name(home_team):
            return "match_odds_home", "match_odds", None, "home"
        if _norm_name(rn) == _norm_name(away_team):
            return "match_odds_away", "match_odds", None, "away"
    if mt == "DRAW_NO_BET":
        if _norm_name(rn) == _norm_name(home_team):
            return "draw_no_bet_home", "draw_no_bet", None, "home"
        if _norm_name(rn) == _norm_name(away_team):
            return "draw_no_bet_away", "draw_no_bet", None, "away"
    if mt == "BOTH_TEAMS_TO_SCORE" and rn.lower() == "yes":
        return "btts_yes", "btts", None, "yes"
    return None, None, None, None


def _build_team_lookup(model: dict) -> set[tuple[str, str]]:
    out: set[tuple[str, str]] = set()
    for row in model.get("team_table", []):
        league = str(row.get("league", "")).strip()
        team_norm = str(row.get("team_norm", "")).strip()
        if league and team_norm:
            out.add((league, team_norm))
    return out


def _predict_model_probability(market_id: str, league: str, home_team: str, away_team: str, goals_model: dict, match_odds_model: dict | None) -> float:
    if market_id.startswith("match_odds_") or market_id.startswith("draw_no_bet_"):
        if match_odds_model is not None:
            probs = predict_match_odds_probabilities(match_odds_model, goals_model, league, home_team, away_team)
            if market_id in probs:
                return float(probs[market_id])
    return float(predict_market_probability(goals_model, league, home_team, away_team, market_id))


def build_live_snapshots(
    catalogue_df: pd.DataFrame,
    books_df: pd.DataFrame,
    model_path: str | Path | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    if catalogue_df is None or catalogue_df.empty:
        return (
            pd.DataFrame(columns=["betfair_market_type"]),
            pd.DataFrame(columns=[
                "fixture_id", "league", "raw_league", "canonical_league", "league_supported",
                "home_team", "away_team", "kickoff_utc", "market_id", "family", "selection_key",
                "line", "odds", "model_prob", "betfair_market_id", "selection_id", "betfair_market_type",
                "model_coverage_ok",
            ]),
        )

    if model_path is None:
        model_path = Path("artifacts") / "models" / "goals_poisson.json"

    goals_model = None
    match_odds_model = None
    calibrators = None
    team_lookup: set[tuple[str, str]] = set()

    try:
        goals_model = load_goals_poisson_model(model_path)
        team_lookup = _build_team_lookup(goals_model)
    except Exception:
        goals_model = None

    try:
        match_odds_model = load_match_odds_model(Path(model_path).with_name("match_odds_model.json"))
    except Exception:
        match_odds_model = None

    try:
        calibrators = load_calibrators(Path(model_path).parents[1] / "calibration" / "calibrators.json")
    except Exception:
        calibrators = None

    allowed_leagues = set(SETTINGS.active_leagues or SETTINGS.leagues)

    if books_df is None or books_df.empty:
        return (
            catalogue_df[["betfair_market_type"]].dropna().drop_duplicates().reset_index(drop=True),
            pd.DataFrame(),
        )

    rows = []
    catalogue_rows = []

    for _, market_row in catalogue_df.iterrows():
        raw_league = str(market_row.get("competition_name", "") or "")
        canonical_league = canonical_competition_name(raw_league)
        league_supported = canonical_league in allowed_leagues if canonical_league else False

        event_name = str(market_row.get("event_name", ""))
        home_team, away_team = _split_event_name(event_name)
        runner_names = _runner_name_map(market_row.get("runners_json"))

        model_coverage_ok = True
        if goals_model is not None and canonical_league:
            home_key = (canonical_league, _norm_name(home_team))
            away_key = (canonical_league, _norm_name(away_team))
            model_coverage_ok = home_key in team_lookup and away_key in team_lookup
        elif goals_model is not None and canonical_league is None:
            model_coverage_ok = False

        market_books = books_df[books_df["betfair_market_id"] == market_row["betfair_market_id"]].copy()
        market_kept = False

        for _, b in market_books.iterrows():
            runner_name = runner_names.get((b["selection_id"], b.get("handicap", 0.0)))
            market_id, family, line, selection_key = _market_id_from_row(market_row["betfair_market_type"], runner_name, home_team, away_team)
            if not market_id:
                continue

            odds = b.get("best_back_price")
            if odds is None:
                continue
            odds = float(odds)

            if goals_model is not None and canonical_league:
                try:
                    model_prob = _predict_model_probability(market_id, canonical_league, home_team, away_team, goals_model, match_odds_model)
                except Exception:
                    model_prob = max(min(1.0 / odds, 0.98), 0.02)
                    model_coverage_ok = False
            else:
                model_prob = max(min(1.0 / odds, 0.98), 0.02)

            model_prob = calibrate_market_probability(model_prob, market_id, calibrators)

            rows.append({
                "fixture_id": market_row.get("event_id"),
                "league": canonical_league or raw_league,
                "raw_league": raw_league,
                "canonical_league": canonical_league,
                "league_supported": league_supported,
                "home_team": home_team,
                "away_team": away_team,
                "kickoff_utc": market_row.get("market_start_time"),
                "market_id": market_id,
                "family": family,
                "selection_key": selection_key,
                "line": line,
                "odds": odds,
                "model_prob": model_prob,
                "betfair_market_id": market_row.get("betfair_market_id"),
                "selection_id": b.get("selection_id"),
                "betfair_market_type": market_row.get("betfair_market_type"),
                "model_coverage_ok": model_coverage_ok,
            })
            market_kept = True

        if market_kept:
            catalogue_rows.append({
                "betfair_market_type": market_row.get("betfair_market_type"),
                "competition_name": raw_league,
                "canonical_league": canonical_league,
                "league_supported": league_supported,
            })

    catalogue_snapshot = pd.DataFrame(catalogue_rows)
    if not catalogue_snapshot.empty:
        catalogue_snapshot = catalogue_snapshot.drop_duplicates().reset_index(drop=True)
    else:
        catalogue_snapshot = pd.DataFrame(columns=["betfair_market_type", "competition_name", "canonical_league", "league_supported"])

    fixture_odds_snapshot = pd.DataFrame(rows)
    return catalogue_snapshot, fixture_odds_snapshot

```

---

## Archivo: `src/betbotpro/data/competition_mapper.py`

```python
from __future__ import annotations

from dataclasses import dataclass
import re
import unicodedata


def _norm_text(text: str) -> str:
    text = str(text or "").strip().lower()
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


ALIASES: dict[str, tuple[str, ...]] = {
    "EPL": ("premier league", "english premier league", "england premier league", "epl"),
    "Championship": ("championship", "english championship", "sky bet championship", "efl championship"),
    "LaLiga": ("laliga", "la liga", "spanish la liga", "primera division", "laliga ea sports"),
    "Eredivisie": ("eredivisie", "dutch eredivisie", "netherlands eredivisie"),
    "BelgianPro": ("belgian pro", "belgian pro league", "pro league", "jupiler pro league"),
}

def canonical_competition_name(raw_name: str) -> str | None:
    text = _norm_text(raw_name)
    if not text:
        return None
    for canonical, patterns in ALIASES.items():
        if text == canonical.lower():
            return canonical
        for pattern in patterns:
            if pattern in text:
                return canonical
    return None

```

---

## Archivo: `src/betbotpro/data/fixtures_repository.py`

```python
from __future__ import annotations

from pathlib import Path

import pandas as pd


def save_csv(df: pd.DataFrame, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    return path

```

---

## Archivo: `src/betbotpro/data/football_data.py`

```python
from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import pandas as pd
import requests

LOGGER = logging.getLogger(__name__)

BASE_URL = "https://www.football-data.co.uk/mmz4281"

DIV_BY_LEAGUE: dict[str, str] = {
    "EPL": "E0",
    "Championship": "E1",
    "LaLiga": "SP1",
    "Eredivisie": "N1",
    "BelgianPro": "B1",
}

REQUIRED_STATS = ["Date", "HomeTeam", "AwayTeam", "FTHG", "FTAG", "HC", "AC", "HS", "AS"]

# Optional bookmaker/market columns frequently present (not always)
OPTIONAL_OU25 = [
    "Avg>2.5",
    "Avg<2.5",
    "B365>2.5",
    "B365<2.5",
    "P>2.5",
    "P<2.5",
]


@dataclass(slots=True)
class BuildReport:
    rows: int
    seasons: list[str]
    leagues: list[str]
    skipped: list[str]


class FootballDataClient:
    def __init__(self, cache_dir: str | Path = "data/cache/football_data") -> None:
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "betbotpro/2.0"})

    @staticmethod
    def default_seasons(seasons_back: int = 5, now: datetime | None = None) -> list[str]:
        dt = now or datetime.utcnow()
        start_year = dt.year if dt.month >= 7 else dt.year - 1
        seasons: list[str] = []
        for i in range(seasons_back):
            s = start_year - i
            e = (s + 1) % 100
            seasons.append(f"{s % 100:02d}{e:02d}")
        return seasons

    def fetch_division(self, season_code: str, div_code: str, force: bool = False) -> pd.DataFrame | None:
        url = f"{BASE_URL}/{season_code}/{div_code}.csv"
        cache_file = self.cache_dir / f"{season_code}_{div_code}.csv"

        if cache_file.exists() and not force:
            try:
                return pd.read_csv(cache_file)
            except Exception as exc:  # noqa: BLE001
                LOGGER.warning("Cache corrupta %s: %s", cache_file, exc)

        try:
            r = self.session.get(url, timeout=30)
            if r.status_code != 200 or not r.text.strip():
                return None
            cache_file.write_text(r.text, encoding="utf-8")
            return pd.read_csv(cache_file)
        except requests.RequestException as exc:
            LOGGER.warning("Error descargando %s: %s", url, exc)
            return None

    def build_historical(
        self,
        output_csv: str | Path,
        leagues: list[str],
        seasons: list[str] | None = None,
        force: bool = False,
    ) -> BuildReport:
        seasons = seasons or self.default_seasons()
        frames: list[pd.DataFrame] = []
        skipped: list[str] = []

        for league in leagues:
            div = DIV_BY_LEAGUE.get(league)
            if not div:
                continue
            for season in seasons:
                df = self.fetch_division(season, div, force=force)
                if df is None:
                    skipped.append(f"{season}:{div}")
                    continue
                norm = self._normalize(df, league, season)
                if norm.empty:
                    skipped.append(f"{season}:{div}")
                    continue
                frames.append(norm)
                LOGGER.info("%s %s -> %d filas", league, season, len(norm))

        if not frames:
            raise RuntimeError("No se pudo descargar ningún histórico válido.")

        out = pd.concat(frames, ignore_index=True)
        out = out.drop_duplicates(subset=["date", "league", "home", "away"]).sort_values(
            ["date", "league", "home", "away"]
        )
        Path(output_csv).parent.mkdir(parents=True, exist_ok=True)
        out.to_csv(output_csv, index=False)

        return BuildReport(
            rows=len(out),
            seasons=seasons,
            leagues=[l for l in leagues if l in DIV_BY_LEAGUE],
            skipped=skipped,
        )

    def _normalize(self, df: pd.DataFrame, league: str, season: str) -> pd.DataFrame:
        missing = [c for c in REQUIRED_STATS if c not in df.columns]
        if missing:
            LOGGER.warning("%s %s sin columnas %s", league, season, missing)
            return pd.DataFrame()

        keep = REQUIRED_STATS + [c for c in OPTIONAL_OU25 if c in df.columns]
        work = df[keep].copy()

        work.rename(
            columns={
                "Date": "date",
                "HomeTeam": "home",
                "AwayTeam": "away",
                "FTHG": "goals_home",
                "FTAG": "goals_away",
                "HC": "corners_home",
                "AC": "corners_away",
                "HS": "shots_home",
                "AS": "shots_away",
            },
            inplace=True,
        )

        # football-data date format is typically dd/mm/yy
        work["date"] = pd.to_datetime(work["date"], dayfirst=True, errors="coerce")
        work["league"] = league
        work["season_code"] = season

        numeric_cols = [
            "goals_home",
            "goals_away",
            "corners_home",
            "corners_away",
            "shots_home",
            "shots_away",
        ]
        for col in numeric_cols:
            work[col] = pd.to_numeric(work[col], errors="coerce")

        for col in [c for c in OPTIONAL_OU25 if c in work.columns]:
            work[col] = pd.to_numeric(work[col], errors="coerce")

        work = work.dropna(
            subset=["date", "home", "away", "corners_home", "corners_away", "shots_home", "shots_away"]
        )
        work["date"] = work["date"].dt.strftime("%Y-%m-%d")

        return work

```

---

## Archivo: `src/betbotpro/domain/__init__.py`

```python

```

---

## Archivo: `src/betbotpro/domain/contracts.py`

```python
REQUIRED_LIVE_COLUMNS = [
    "fixture_id",
    "kickoff_utc",
    "league",
    "home_team",
    "away_team",
    "market_id",
    "selection_key",
    "line",
    "odds",
]

REQUIRED_PICK_COLUMNS = [
    "fixture_id",
    "market_id",
    "selection_key",
    "line",
    "odds",
    "calibrated_prob",
    "edge",
    "ev",
    "stake",
]

```

---

## Archivo: `src/betbotpro/domain/entities.py`

```python
from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(slots=True)
class Fixture:
    fixture_id: str
    kickoff_utc: str
    league: str
    home_team: str
    away_team: str


@dataclass(slots=True)
class MarketCandidate:
    fixture_id: str
    market_id: str
    selection_key: str
    line: float | None
    odds: float
    implied_prob: float
    raw_model_prob: float
    calibrated_prob: float
    edge: float
    ev: float


@dataclass(slots=True)
class MarketStateRecord:
    market_id: str
    family: str
    selection_key: str
    line: float | None
    quality_status: str
    operational_status: str
    live_enabled: bool
    sample_size_validation: int
    notes: str = ""


@dataclass(slots=True)
class ValidationResult:
    market_id: str
    sample_size: int
    brier: float | None = None
    log_loss: float | None = None
    roc_auc: float | None = None
    accuracy: float | None = None
    calibration_error: float | None = None
    roi_proxy: float | None = None
    extra: dict[str, Any] | None = None

```

---

## Archivo: `src/betbotpro/domain/enums.py`

```python
from __future__ import annotations

from enum import Enum


class MarketStatus(str, Enum):
    TRAINING = "training"
    VALIDATED = "validated"
    LIVE_ENABLED = "live_enabled"
    DEGRADED = "degraded"
    DISABLED = "disabled"


class OperationalStatus(str, Enum):
    LIVE_BLOCKED = "live_blocked"
    LIVE_ENABLED = "live_enabled"


class MetricFamily(str, Enum):
    BINARY_PROB = "binary_prob"
    MULTICLASS_PROB = "multiclass_prob"

```

---

## Archivo: `src/betbotpro/features/__init__.py`

```python

```

---

## Archivo: `src/betbotpro/features/builder.py`

```python
from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass
from typing import Deque

import numpy as np
import pandas as pd

# Unified feature set for all markets
FEATURES = [
    "elo_diff",
    "home_elo",
    "away_elo",
    "home_goals_for_h5",
    "home_goals_against_h5",
    "away_goals_for_a5",
    "away_goals_against_a5",
    "home_corners_for_h5",
    "home_corners_against_h5",
    "away_corners_for_a5",
    "away_corners_against_a5",
    "home_shots_for_h5",
    "home_shots_against_h5",
    "away_shots_for_a5",
    "away_shots_against_a5",
    "expected_goals_total",
    "expected_corners_total",
    "league_avg_goals",
    "league_avg_corners",
    "form_diff_5",
]


@dataclass
class LeagueRolling:
    window: int = 40

    def __post_init__(self) -> None:
        self.goals: dict[str, Deque[float]] = defaultdict(lambda: deque(maxlen=self.window))
        self.corners: dict[str, Deque[float]] = defaultdict(lambda: deque(maxlen=self.window))

    def update(self, league: str, goals_total: float, corners_total: float) -> None:
        league = league or "GLOBAL"
        self.goals[league].append(float(goals_total))
        self.corners[league].append(float(corners_total))

    def get(self, league: str) -> tuple[float, float]:
        league = league or "GLOBAL"
        g = float(np.mean(self.goals[league])) if self.goals[league] else 2.6
        c = float(np.mean(self.corners[league])) if self.corners[league] else 9.7
        return g, c


class FeatureBuilder:
    def __init__(self, window: int = 5) -> None:
        self.window = window

        self.elo: dict[str, float] = defaultdict(lambda: 1500.0)
        self.league_roll = LeagueRolling(window=40)

        self.h_goals_for: dict[str, Deque[float]] = defaultdict(lambda: deque(maxlen=window))
        self.h_goals_against: dict[str, Deque[float]] = defaultdict(lambda: deque(maxlen=window))
        self.a_goals_for: dict[str, Deque[float]] = defaultdict(lambda: deque(maxlen=window))
        self.a_goals_against: dict[str, Deque[float]] = defaultdict(lambda: deque(maxlen=window))

        self.h_corners_for: dict[str, Deque[float]] = defaultdict(lambda: deque(maxlen=window))
        self.h_corners_against: dict[str, Deque[float]] = defaultdict(lambda: deque(maxlen=window))
        self.a_corners_for: dict[str, Deque[float]] = defaultdict(lambda: deque(maxlen=window))
        self.a_corners_against: dict[str, Deque[float]] = defaultdict(lambda: deque(maxlen=window))

        self.h_shots_for: dict[str, Deque[float]] = defaultdict(lambda: deque(maxlen=window))
        self.h_shots_against: dict[str, Deque[float]] = defaultdict(lambda: deque(maxlen=window))
        self.a_shots_for: dict[str, Deque[float]] = defaultdict(lambda: deque(maxlen=window))
        self.a_shots_against: dict[str, Deque[float]] = defaultdict(lambda: deque(maxlen=window))

        self.h_points: dict[str, Deque[float]] = defaultdict(lambda: deque(maxlen=window))
        self.a_points: dict[str, Deque[float]] = defaultdict(lambda: deque(maxlen=window))

    def features_for(self, row: pd.Series) -> dict[str, float]:
        home = str(row["home"])
        away = str(row["away"])
        league = str(row.get("league", "GLOBAL"))

        hg_for = _mean(self.h_goals_for[home])
        hg_against = _mean(self.h_goals_against[home])
        ag_for = _mean(self.a_goals_for[away])
        ag_against = _mean(self.a_goals_against[away])

        hc_for = _mean(self.h_corners_for[home])
        hc_against = _mean(self.h_corners_against[home])
        ac_for = _mean(self.a_corners_for[away])
        ac_against = _mean(self.a_corners_against[away])

        hs_for = _mean(self.h_shots_for[home])
        hs_against = _mean(self.h_shots_against[home])
        as_for = _mean(self.a_shots_for[away])
        as_against = _mean(self.a_shots_against[away])

        league_avg_goals, league_avg_corners = self.league_roll.get(league)

        expected_goals_total = max(0.1, 0.55 * (hg_for + ag_for) + 0.45 * (hg_against + ag_against))
        expected_corners_total = max(0.1, 0.55 * (hc_for + ac_for) + 0.45 * (hc_against + ac_against))

        form_diff = _mean(self.h_points[home]) - _mean(self.a_points[away])

        home_elo = self.elo[home]
        away_elo = self.elo[away]

        return {
            "elo_diff": home_elo - away_elo,
            "home_elo": home_elo,
            "away_elo": away_elo,
            "home_goals_for_h5": hg_for,
            "home_goals_against_h5": hg_against,
            "away_goals_for_a5": ag_for,
            "away_goals_against_a5": ag_against,
            "home_corners_for_h5": hc_for,
            "home_corners_against_h5": hc_against,
            "away_corners_for_a5": ac_for,
            "away_corners_against_a5": ac_against,
            "home_shots_for_h5": hs_for,
            "home_shots_against_h5": hs_against,
            "away_shots_for_a5": as_for,
            "away_shots_against_a5": as_against,
            "expected_goals_total": expected_goals_total,
            "expected_corners_total": expected_corners_total,
            "league_avg_goals": league_avg_goals,
            "league_avg_corners": league_avg_corners,
            "form_diff_5": form_diff,
        }

    def update(self, row: pd.Series) -> None:
        home = str(row["home"])
        away = str(row["away"])
        league = str(row.get("league", "GLOBAL"))

        gh = float(row.get("goals_home", 0.0))
        ga = float(row.get("goals_away", 0.0))
        ch = float(row.get("corners_home", 0.0))
        ca = float(row.get("corners_away", 0.0))
        sh = float(row.get("shots_home", 0.0))
        sa = float(row.get("shots_away", 0.0))

        self.h_goals_for[home].append(gh)
        self.h_goals_against[home].append(ga)
        self.a_goals_for[away].append(ga)
        self.a_goals_against[away].append(gh)

        self.h_corners_for[home].append(ch)
        self.h_corners_against[home].append(ca)
        self.a_corners_for[away].append(ca)
        self.a_corners_against[away].append(ch)

        self.h_shots_for[home].append(sh)
        self.h_shots_against[home].append(sa)
        self.a_shots_for[away].append(sa)
        self.a_shots_against[away].append(sh)

        self.h_points[home].append(_points(gh, ga))
        self.a_points[away].append(_points(ga, gh))

        self.league_roll.update(league, goals_total=gh + ga, corners_total=ch + ca)
        self._update_elo(home, away, gh, ga)

    def build_frame(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        df = df.sort_values("date").reset_index(drop=True)

        feats = []
        for _, row in df.iterrows():
            feats.append(self.features_for(row))
            self.update(row)
        feat_df = pd.DataFrame.from_records(feats)
        return pd.concat([df, feat_df], axis=1)

    def _update_elo(self, home: str, away: str, gh: float, ga: float, k: float = 20.0) -> None:
        expected_home = 1.0 / (1.0 + 10 ** ((self.elo[away] - self.elo[home]) / 400))
        actual_home = 1.0 if gh > ga else 0.5 if gh == ga else 0.0
        delta = k * (actual_home - expected_home)
        self.elo[home] += delta
        self.elo[away] -= delta


def _mean(values: Deque[float]) -> float:
    return float(np.mean(values)) if values else 0.0


def _points(goals_for: float, goals_against: float) -> float:
    if goals_for > goals_against:
        return 3.0
    if goals_for == goals_against:
        return 1.0
    return 0.0

```

---

## Archivo: `src/betbotpro/features/feature_schema.py`

```python
"""Schema formal de features. TODO."""

```

---

## Archivo: `src/betbotpro/features/live_builder.py`

```python
"""Construcción de features live compatibles con train. TODO."""

```

---

## Archivo: `src/betbotpro/features/transforms.py`

```python
"""Transformaciones auxiliares de features. TODO."""

```

---

## Archivo: `src/betbotpro/live/__init__.py`

```python

```

---

## Archivo: `src/betbotpro/live/explainer.py`

```python
from __future__ import annotations


def explain_candidate(row: dict) -> str:
    return row.get("reason", "mercado v4 pendiente de explicación detallada")

```

---

## Archivo: `src/betbotpro/live/filters.py`

```python
from __future__ import annotations

import pandas as pd


def apply_live_market_filters(
    market_state_df: pd.DataFrame,
    availability_df: pd.DataFrame,
) -> pd.DataFrame:
    if market_state_df is None or market_state_df.empty:
        return pd.DataFrame()

    if availability_df is None or availability_df.empty:
        out = market_state_df.copy()
        out["available"] = False
        out["availability_reason"] = "no_availability_snapshot"
        out["live_allowed_now"] = False
        return out

    merged = market_state_df.merge(
        availability_df[["market_id", "available", "availability_reason"]],
        on="market_id",
        how="left",
    )

    merged["available"] = merged["available"].fillna(False)
    merged["availability_reason"] = merged["availability_reason"].fillna("market_not_mapped")
    merged["live_allowed_now"] = (
        merged["live_enabled"].fillna(False).astype(bool)
        & merged["available"].fillna(False).astype(bool)
    )

    return merged.sort_values(["live_allowed_now", "market_id"], ascending=[False, True]).reset_index(drop=True)

```

---

## Archivo: `src/betbotpro/live/scorer.py`

```python
from __future__ import annotations

import pandas as pd


def _implied_prob(odds: pd.Series) -> pd.Series:
    odds = pd.to_numeric(odds, errors="coerce")
    return 1.0 / odds


def score_live_candidates(
    live_market_view_df: pd.DataFrame,
    fixture_odds_df: pd.DataFrame,
) -> pd.DataFrame:
    if live_market_view_df is None or live_market_view_df.empty:
        return pd.DataFrame()

    if fixture_odds_df is None or fixture_odds_df.empty:
        return pd.DataFrame()

    allowed = live_market_view_df[live_market_view_df["live_allowed_now"] == True].copy()
    if allowed.empty:
        return pd.DataFrame()

    required_cols = [
        "fixture_id",
        "league",
        "home_team",
        "away_team",
        "kickoff_utc",
        "market_id",
        "family",
        "selection_key",
        "line",
        "odds",
        "model_prob",
    ]
    missing = [c for c in required_cols if c not in fixture_odds_df.columns]
    if missing:
        raise ValueError(f"fixture_odds_df no tiene columnas requeridas: {missing}")

    allowed_cols = [c for c in allowed.columns if c not in {"fixture_id", "league", "home_team", "away_team", "kickoff_utc", "odds", "model_prob"}]
    merged = fixture_odds_df.merge(
        allowed[allowed_cols],
        on="market_id",
        how="inner",
    )

    if merged.empty:
        return pd.DataFrame()

    merged["odds"] = pd.to_numeric(merged["odds"], errors="coerce")
    merged["model_prob"] = pd.to_numeric(merged["model_prob"], errors="coerce")
    merged["line"] = pd.to_numeric(merged["line"], errors="coerce")
    merged = merged.dropna(subset=["odds", "model_prob"])

    merged = merged[merged["odds"] > 1.01].copy()
    if merged.empty:
        return pd.DataFrame()

    merged["implied_prob"] = _implied_prob(merged["odds"])
    merged["edge"] = merged["model_prob"] - merged["implied_prob"]
    merged["ev"] = (merged["model_prob"] * merged["odds"]) - 1.0

    merged["fixture_label"] = (
        merged["home_team"].astype(str) + " vs " + merged["away_team"].astype(str)
    )

    return merged.sort_values(
        ["ev", "edge", "fixture_id", "market_id"],
        ascending=[False, False, True, True],
    ).reset_index(drop=True)
```

---

## Archivo: `src/betbotpro/live/selector_input.py`

```python
"""Preparación de entrada al selector. TODO."""

```

---

## Archivo: `src/betbotpro/markets/__init__.py`

```python

```

---

## Archivo: `src/betbotpro/markets/availability.py`

```python
from __future__ import annotations

import pandas as pd


BETFAIR_MARKET_TO_MARKET_ID = {
    "OVER_UNDER_15": ["goals_ou_over_1_5", "goals_ou_under_1_5"],
    "OVER_UNDER_25": ["goals_ou_over_2_5", "goals_ou_under_2_5"],
    "OVER_UNDER_35": ["goals_ou_over_3_5", "goals_ou_under_3_5"],
    "OVER_UNDER_45": ["goals_ou_over_4_5", "goals_ou_under_4_5"],
    "MATCH_ODDS": ["match_odds_home", "match_odds_draw", "match_odds_away"],
    "DRAW_NO_BET": ["draw_no_bet_home", "draw_no_bet_away"],
    "BOTH_TEAMS_TO_SCORE": ["btts_yes"],
    "OVER_UNDER_85_CORNERS": ["corners_ou_over_8_5", "corners_ou_under_8_5"],
    "OVER_UNDER_95_CORNERS": ["corners_ou_over_9_5", "corners_ou_under_9_5"],
}


def availability_from_betfair_catalogue(catalogue_df: pd.DataFrame) -> pd.DataFrame:
    if catalogue_df is None or catalogue_df.empty:
        return pd.DataFrame(
            columns=[
                "market_id",
                "betfair_market_type",
                "available",
                "availability_reason",
            ]
        )

    rows = []

    if "betfair_market_type" not in catalogue_df.columns:
        raise ValueError("catalogue_df debe contener la columna 'betfair_market_type'")

    seen_types = set(catalogue_df["betfair_market_type"].dropna().astype(str).unique())

    for bf_market_type, market_ids in BETFAIR_MARKET_TO_MARKET_ID.items():
        for market_id in market_ids:
            rows.append(
                {
                    "market_id": market_id,
                    "betfair_market_type": bf_market_type,
                    "available": bf_market_type in seen_types,
                    "availability_reason": (
                        "betfair_catalogue_present"
                        if bf_market_type in seen_types
                        else "betfair_catalogue_missing"
                    ),
                }
            )

    return pd.DataFrame(rows)

```

---

## Archivo: `src/betbotpro/markets/catalog_map.py`

```python
"""Betfair market type to internal market mapping placeholder."""

```

---

## Archivo: `src/betbotpro/markets/definitions.py`

```python
GOALS_FAMILY = "goals_ou"
BTTS_FAMILY = "btts"
MATCH_ODDS_FAMILY = "match_odds"
DRAW_NO_BET_FAMILY = "draw_no_bet"
CORNERS_FAMILY = "corners_ou"

```

---

## Archivo: `src/betbotpro/markets/registry.py`

```python
from __future__ import annotations

from betbotpro.config import SETTINGS
from betbotpro.markets.definitions import (
    BTTS_FAMILY,
    CORNERS_FAMILY,
    DRAW_NO_BET_FAMILY,
    GOALS_FAMILY,
    MATCH_ODDS_FAMILY,
)


def build_market_registry() -> list[dict]:
    registry: list[dict] = []
    for line in SETTINGS.model.goals_lines:
        line_token = str(line).replace(".", "_")
        registry.append({
            "market_id": f"goals_ou_over_{line_token}",
            "family": GOALS_FAMILY,
            "selection_key": "over",
            "line": line,
            "target_builder": "target_goals_over",
            "model_name": "goals_poisson",
            "calibrator_name": SETTINGS.model.calibration,
            "metric_family": "binary_prob",
            "betfair_market_type": f"OVER_UNDER_{int(line*10):02d}",
            "supports_live": True,
        })
        registry.append({
            "market_id": f"goals_ou_under_{line_token}",
            "family": GOALS_FAMILY,
            "selection_key": "under",
            "line": line,
            "target_builder": "target_goals_under",
            "model_name": "goals_poisson",
            "calibrator_name": SETTINGS.model.calibration,
            "metric_family": "binary_prob",
            "betfair_market_type": f"OVER_UNDER_{int(line*10):02d}",
            "supports_live": True,
        })
    registry.extend([
        {
            "market_id": "btts_yes",
            "family": BTTS_FAMILY,
            "selection_key": "yes",
            "line": None,
            "target_builder": "target_btts_yes",
            "model_name": "goals_poisson",
            "calibrator_name": SETTINGS.model.calibration,
            "metric_family": "binary_prob",
            "betfair_market_type": "BOTH_TEAMS_TO_SCORE",
            "supports_live": True,
        },
        {
            "market_id": "match_odds_home",
            "family": MATCH_ODDS_FAMILY,
            "selection_key": "home",
            "line": None,
            "target_builder": "target_match_home",
            "model_name": "match_odds_model",
            "calibrator_name": SETTINGS.model.calibration,
            "metric_family": "multiclass_prob",
            "betfair_market_type": "MATCH_ODDS",
            "supports_live": True,
        },
        {
            "market_id": "match_odds_draw",
            "family": MATCH_ODDS_FAMILY,
            "selection_key": "draw",
            "line": None,
            "target_builder": "target_match_draw",
            "model_name": "match_odds_model",
            "calibrator_name": SETTINGS.model.calibration,
            "metric_family": "multiclass_prob",
            "betfair_market_type": "MATCH_ODDS",
            "supports_live": True,
        },
        {
            "market_id": "match_odds_away",
            "family": MATCH_ODDS_FAMILY,
            "selection_key": "away",
            "line": None,
            "target_builder": "target_match_away",
            "model_name": "match_odds_model",
            "calibrator_name": SETTINGS.model.calibration,
            "metric_family": "multiclass_prob",
            "betfair_market_type": "MATCH_ODDS",
            "supports_live": True,
        },
        {
            "market_id": "draw_no_bet_home",
            "family": DRAW_NO_BET_FAMILY,
            "selection_key": "home",
            "line": None,
            "target_builder": "target_dnb_home",
            "model_name": "match_odds_model",
            "calibrator_name": SETTINGS.model.calibration,
            "metric_family": "binary_prob",
            "betfair_market_type": "DRAW_NO_BET",
            "supports_live": True,
        },
        {
            "market_id": "draw_no_bet_away",
            "family": DRAW_NO_BET_FAMILY,
            "selection_key": "away",
            "line": None,
            "target_builder": "target_dnb_away",
            "model_name": "match_odds_model",
            "calibrator_name": SETTINGS.model.calibration,
            "metric_family": "binary_prob",
            "betfair_market_type": "DRAW_NO_BET",
            "supports_live": True,
        },
    ])
    for line in SETTINGS.model.corners_lines:
        line_token = str(line).replace(".", "_")
        registry.extend([
            {
                "market_id": f"corners_ou_over_{line_token}",
                "family": CORNERS_FAMILY,
                "selection_key": "over",
                "line": line,
                "target_builder": "target_corners_over",
                "model_name": "corners_ml",
                "calibrator_name": SETTINGS.model.calibration,
                "metric_family": "binary_prob",
                "betfair_market_type": "CORNERS_OVER_UNDER",
                "supports_live": False,
            },
            {
                "market_id": f"corners_ou_under_{line_token}",
                "family": CORNERS_FAMILY,
                "selection_key": "under",
                "line": line,
                "target_builder": "target_corners_under",
                "model_name": "corners_ml",
                "calibrator_name": SETTINGS.model.calibration,
                "metric_family": "binary_prob",
                "betfair_market_type": "CORNERS_OVER_UNDER",
                "supports_live": False,
            },
        ])
    return registry

```

---

## Archivo: `src/betbotpro/markets/targets.py`

```python
from __future__ import annotations

import pandas as pd


def _safe_series(df: pd.DataFrame, col: str, default: float = 0.0) -> pd.Series:
    aliases = {
        "FTHG": ["FTHG", "goals_home"],
        "FTAG": ["FTAG", "goals_away"],
        "HC": ["HC", "corners_home"],
        "AC": ["AC", "corners_away"],
    }
    for candidate in aliases.get(col, [col]):
        if candidate in df.columns:
            return pd.to_numeric(df[candidate], errors="coerce").fillna(default)
    return pd.Series(default, index=df.index, dtype=float)


def _goals_total(df: pd.DataFrame) -> pd.Series:
    return _safe_series(df, "FTHG") + _safe_series(df, "FTAG")


def _corners_total(df: pd.DataFrame) -> pd.Series:
    return _safe_series(df, "HC") + _safe_series(df, "AC")


def target_goals_over(df: pd.DataFrame, line: float) -> pd.Series:
    return (_goals_total(df) > float(line)).astype(int)


def target_goals_under(df: pd.DataFrame, line: float) -> pd.Series:
    return (_goals_total(df) < float(line)).astype(int)


def target_btts_yes(df: pd.DataFrame) -> pd.Series:
    return ((_safe_series(df, "FTHG") > 0) & (_safe_series(df, "FTAG") > 0)).astype(int)


def target_match_home(df: pd.DataFrame) -> pd.Series:
    return (_safe_series(df, "FTHG") > _safe_series(df, "FTAG")).astype(int)


def target_match_draw(df: pd.DataFrame) -> pd.Series:
    return (_safe_series(df, "FTHG") == _safe_series(df, "FTAG")).astype(int)


def target_match_away(df: pd.DataFrame) -> pd.Series:
    return (_safe_series(df, "FTHG") < _safe_series(df, "FTAG")).astype(int)


def target_dnb_home(df: pd.DataFrame) -> pd.Series:
    return (_safe_series(df, "FTHG") > _safe_series(df, "FTAG")).astype(int)


def target_dnb_away(df: pd.DataFrame) -> pd.Series:
    return (_safe_series(df, "FTHG") < _safe_series(df, "FTAG")).astype(int)


def target_corners_over(df: pd.DataFrame, line: float) -> pd.Series:
    return (_corners_total(df) > float(line)).astype(int)


def target_corners_under(df: pd.DataFrame, line: float) -> pd.Series:
    return (_corners_total(df) < float(line)).astype(int)


def build_target_for_market_row(df: pd.DataFrame, market_row: pd.Series) -> pd.Series:
    target_builder = str(market_row.get("target_builder", ""))
    line = market_row.get("line", None)

    if target_builder == "target_goals_over":
        return target_goals_over(df, float(line))
    if target_builder == "target_goals_under":
        return target_goals_under(df, float(line))
    if target_builder == "target_btts_yes":
        return target_btts_yes(df)
    if target_builder == "target_match_home":
        return target_match_home(df)
    if target_builder == "target_match_draw":
        return target_match_draw(df)
    if target_builder == "target_match_away":
        return target_match_away(df)
    if target_builder == "target_dnb_home":
        return target_dnb_home(df)
    if target_builder == "target_dnb_away":
        return target_dnb_away(df)
    if target_builder == "target_corners_over":
        return target_corners_over(df, float(line))
    if target_builder == "target_corners_under":
        return target_corners_under(df, float(line))
    raise ValueError(f"target_builder no soportado: {target_builder}")

```

---

## Archivo: `src/betbotpro/models/__init__.py`

```python

```

---

## Archivo: `src/betbotpro/models/base.py`

```python
from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class ModelArtifact:
    name: str
    version: str
    payload: Any

```

---

## Archivo: `src/betbotpro/models/calibrators.py`

```python
from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression

from betbotpro.markets.registry import build_market_registry
from betbotpro.markets.targets import build_target_for_market_row
from betbotpro.validation.market_evaluator import _heuristic_probability


def _clip_probs(values, eps: float = 1e-6) -> np.ndarray:
    arr = np.asarray(values, dtype=float)
    return np.clip(arr, eps, 1.0 - eps)


def _fit_sigmoid(y_true: Iterable[float], y_prob: Iterable[float]) -> dict:
    y_true = np.asarray(list(y_true), dtype=int)
    x = _clip_probs(y_prob)
    logits = np.log(x / (1.0 - x)).reshape(-1, 1)

    if len(np.unique(y_true)) < 2:
        return {"kind": "identity"}

    model = LogisticRegression(solver="lbfgs", random_state=42)
    model.fit(logits, y_true)
    return {"kind": "sigmoid", "coef": float(model.coef_[0][0]), "intercept": float(model.intercept_[0])}


def _fit_isotonic(y_true: Iterable[float], y_prob: Iterable[float]) -> dict:
    y_true = np.asarray(list(y_true), dtype=float)
    x = _clip_probs(y_prob)
    if len(np.unique(y_true)) < 2:
        return {"kind": "identity"}
    iso = IsotonicRegression(y_min=0.0, y_max=1.0, out_of_bounds="clip")
    iso.fit(x, y_true)
    return {
        "kind": "isotonic",
        "x_thresholds": [float(v) for v in iso.X_thresholds_],
        "y_thresholds": [float(v) for v in iso.y_thresholds_],
    }


def apply_calibration(probabilities, calibrator: dict | None) -> np.ndarray:
    probs = _clip_probs(probabilities)
    if not calibrator or calibrator.get("kind") in {None, "identity"}:
        return probs

    kind = calibrator.get("kind")
    if kind == "sigmoid":
        coef = float(calibrator.get("coef", 1.0))
        intercept = float(calibrator.get("intercept", 0.0))
        logits = np.log(probs / (1.0 - probs))
        out = 1.0 / (1.0 + np.exp(-(coef * logits + intercept)))
        return _clip_probs(out)

    if kind == "isotonic":
        xp = np.asarray(calibrator.get("x_thresholds", []), dtype=float)
        fp = np.asarray(calibrator.get("y_thresholds", []), dtype=float)
        if len(xp) < 2 or len(fp) < 2:
            return probs
        out = np.interp(probs, xp, fp, left=fp[0], right=fp[-1])
        return _clip_probs(out)

    return probs


def fit_market_calibrators(historical_df: pd.DataFrame, method: str = "sigmoid") -> dict:
    registry = pd.DataFrame(build_market_registry())
    calibrators: dict[str, dict] = {}
    for _, market_row in registry.iterrows():
        y_true = build_target_for_market_row(historical_df, market_row).astype(int).to_numpy()
        y_prob = np.asarray(_heuristic_probability(historical_df, market_row), dtype=float)
        if len(y_true) < 50:
            calibrators[str(market_row["market_id"])] = {"kind": "identity"}
            continue
        cal = _fit_isotonic(y_true, y_prob) if method == "isotonic" else _fit_sigmoid(y_true, y_prob)
        cal["method"] = method
        calibrators[str(market_row["market_id"])] = cal
    return {"method": method, "markets": calibrators}


def save_calibrators(calibrators: dict, path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(calibrators, ensure_ascii=False, indent=2), encoding="utf-8")


def load_calibrators(path: str | Path) -> dict:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"No existe calibrators.json: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def calibrate_market_probability(probability: float, market_id: str, calibrators: dict | None) -> float:
    if calibrators is None:
        return float(_clip_probs([probability])[0])
    market_cal = calibrators.get("markets", {}).get(str(market_id))
    return float(apply_calibration([probability], market_cal)[0])

```

---

## Archivo: `src/betbotpro/models/corners_ml.py`

```python
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


def fit_corners_model(historical_df: pd.DataFrame) -> dict:
    required = ["league", "corners_home", "corners_away"]
    missing = [c for c in required if c not in historical_df.columns]
    if missing:
        raise ValueError(f"historical_df no tiene columnas requeridas: {missing}")
    df = historical_df.copy()
    df["corners_home"] = pd.to_numeric(df["corners_home"], errors="coerce").fillna(0.0)
    df["corners_away"] = pd.to_numeric(df["corners_away"], errors="coerce").fillna(0.0)
    rows = []
    for league, g in df.groupby("league"):
        rows.append({
            "league": league,
            "home_avg": float(g["corners_home"].mean()),
            "away_avg": float(g["corners_away"].mean()),
            "total_avg": float((g["corners_home"] + g["corners_away"]).mean()),
            "matches": int(len(g)),
        })
    global_total = float((df["corners_home"] + df["corners_away"]).mean())
    return {"global_total_avg": global_total, "league_table": rows}


def predict_corners_total_mean(model: dict, league: str) -> float:
    for row in model.get("league_table", []):
        if str(row.get("league")) == str(league):
            return float(row.get("total_avg", model.get("global_total_avg", 10.0)))
    return float(model.get("global_total_avg", 10.0))


def save_corners_model(model: dict, path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(model, ensure_ascii=False, indent=2), encoding="utf-8")


def load_corners_model(path: str | Path) -> dict:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"No existe corners model: {path}")
    return json.loads(path.read_text(encoding="utf-8"))

```

---

## Archivo: `src/betbotpro/models/goals_poisson.py`

```python
from __future__ import annotations

import json
import math
import re
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd


def _norm_name(text: str) -> str:
    text = str(text or "").strip().lower()
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _poisson_pmf(lmbda: float, k: int) -> float:
    return math.exp(-lmbda) * (lmbda ** k) / math.factorial(k)


def _score_matrix(lambda_home: float, lambda_away: float, max_goals: int = 10) -> np.ndarray:
    hp = np.array([_poisson_pmf(lambda_home, i) for i in range(max_goals + 1)], dtype=float)
    ap = np.array([_poisson_pmf(lambda_away, i) for i in range(max_goals + 1)], dtype=float)
    mat = np.outer(hp, ap)
    s = mat.sum()
    if s > 0:
        mat = mat / s
    return mat


def _over_prob(mat: np.ndarray, line: float) -> float:
    threshold = int(math.floor(line + 1e-9))
    total = 0.0
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            if i + j > threshold:
                total += mat[i, j]
    return float(total)


def _under_prob(mat: np.ndarray, line: float) -> float:
    threshold = int(math.floor(line + 1e-9))
    total = 0.0
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            if i + j < threshold:
                total += mat[i, j]
    return float(total)


def _btts_yes_prob(mat: np.ndarray) -> float:
    total = 0.0
    for i in range(1, mat.shape[0]):
        for j in range(1, mat.shape[1]):
            total += mat[i, j]
    return float(total)


def _match_probs(mat: np.ndarray) -> tuple[float, float, float]:
    home = 0.0
    draw = 0.0
    away = 0.0
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            if i > j:
                home += mat[i, j]
            elif i == j:
                draw += mat[i, j]
            else:
                away += mat[i, j]
    return float(home), float(draw), float(away)


def fit_goals_poisson_model(
    historical_df: pd.DataFrame,
    prior_weight: float = 8.0,
) -> dict:
    df = historical_df.copy()

    required = ["home", "away", "goals_home", "goals_away", "league"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"historical_df no tiene columnas requeridas: {missing}")

    df["home"] = df["home"].astype(str)
    df["away"] = df["away"].astype(str)
    df["league"] = df["league"].astype(str)
    df["home_norm"] = df["home"].map(_norm_name)
    df["away_norm"] = df["away"].map(_norm_name)

    df["goals_home"] = pd.to_numeric(df["goals_home"], errors="coerce").fillna(0.0)
    df["goals_away"] = pd.to_numeric(df["goals_away"], errors="coerce").fillna(0.0)

    league_rows = []
    for league, g in df.groupby("league"):
        league_rows.append(
            {
                "league": league,
                "home_avg": float(g["goals_home"].mean()),
                "away_avg": float(g["goals_away"].mean()),
                "total_avg": float((g["goals_home"] + g["goals_away"]).mean()),
                "matches": int(len(g)),
            }
        )
    league_df = pd.DataFrame(league_rows)

    global_home_avg = float(df["goals_home"].mean())
    global_away_avg = float(df["goals_away"].mean())
    global_total_avg = float((df["goals_home"] + df["goals_away"]).mean())


    team_rows = []

    # stats home
    home_stats = (
        df.groupby(["league", "home_norm"])
        .agg(
            home_matches=("home_norm", "size"),
            home_scored=("goals_home", "mean"),
            home_conceded=("goals_away", "mean"),
        )
        .reset_index()
    )

    away_stats = (
        df.groupby(["league", "away_norm"])
        .agg(
            away_matches=("away_norm", "size"),
            away_scored=("goals_away", "mean"),
            away_conceded=("goals_home", "mean"),
        )
        .reset_index()
    )

    merged = pd.merge(
        home_stats,
        away_stats,
        left_on=["league", "home_norm"],
        right_on=["league", "away_norm"],
        how="outer",
    )

    merged["team_norm"] = merged["home_norm"].combine_first(merged["away_norm"])
    merged = merged.drop(columns=["home_norm", "away_norm"])

    merged = merged.merge(league_df, on="league", how="left")

    for _, row in merged.iterrows():
        hm = float(row.get("home_matches", 0) or 0)
        am = float(row.get("away_matches", 0) or 0)

        home_scored = float(row.get("home_scored", row["home_avg"]) or row["home_avg"])
        home_conceded = float(row.get("home_conceded", row["away_avg"]) or row["away_avg"])
        away_scored = float(row.get("away_scored", row["away_avg"]) or row["away_avg"])
        away_conceded = float(row.get("away_conceded", row["home_avg"]) or row["home_avg"])

        shr_home_scored = (home_scored * hm + row["home_avg"] * prior_weight) / (hm + prior_weight)
        shr_home_conceded = (home_conceded * hm + row["away_avg"] * prior_weight) / (hm + prior_weight)
        shr_away_scored = (away_scored * am + row["away_avg"] * prior_weight) / (am + prior_weight)
        shr_away_conceded = (away_conceded * am + row["home_avg"] * prior_weight) / (am + prior_weight)

        team_rows.append(
            {
                "league": row["league"],
                "team_norm": row["team_norm"],
                "home_matches": int(hm),
                "away_matches": int(am),
                "home_attack_strength": float(shr_home_scored / max(row["home_avg"], 0.1)),
                "home_defense_strength": float(shr_home_conceded / max(row["away_avg"], 0.1)),
                "away_attack_strength": float(shr_away_scored / max(row["away_avg"], 0.1)),
                "away_defense_strength": float(shr_away_conceded / max(row["home_avg"], 0.1)),
            }
        )

    model = {
        "global_home_avg": global_home_avg,
        "global_away_avg": global_away_avg,
        "global_total_avg": global_total_avg,
        "prior_weight": float(prior_weight),
        "league_table": league_df.to_dict(orient="records"),
        "team_table": pd.DataFrame(team_rows).to_dict(orient="records"),
    }
    return model


def save_goals_poisson_model(model: dict, path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(model, ensure_ascii=False, indent=2), encoding="utf-8")


def load_goals_poisson_model(path: str | Path) -> dict:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"No existe modelo goals_poisson: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def _league_row(model: dict, league: str) -> dict:
    for row in model.get("league_table", []):
        if str(row.get("league")) == str(league):
            return row
    return {
        "league": league,
        "home_avg": float(model["global_home_avg"]),
        "away_avg": float(model["global_away_avg"]),
        "total_avg": float(model["global_total_avg"]),
        "matches": 0,
    }


def _team_row(model: dict, league: str, team_name: str) -> dict:
    team_norm = _norm_name(team_name)
    for row in model.get("team_table", []):
        if str(row.get("league")) == str(league) and str(row.get("team_norm")) == team_norm:
            return row
    return {
        "league": league,
        "team_norm": team_norm,
        "home_attack_strength": 1.0,
        "home_defense_strength": 1.0,
        "away_attack_strength": 1.0,
        "away_defense_strength": 1.0,
        "home_matches": 0,
        "away_matches": 0,
    }


def predict_fixture_distribution(
    model: dict,
    league: str,
    home_team: str,
    away_team: str,
    max_goals: int = 10,
) -> dict:
    league_row = _league_row(model, league)
    home_row = _team_row(model, league, home_team)
    away_row = _team_row(model, league, away_team)

    params = model.get("variant_params", {}) if isinstance(model, dict) else {}
    home_advantage = float(params.get("home_advantage", 1.0))
    total_goals_scale = float(params.get("total_goals_scale", 1.0))

    lambda_home = (
        float(league_row["home_avg"])
        * float(home_row["home_attack_strength"])
        * float(away_row["away_defense_strength"])
        * home_advantage
        * total_goals_scale
    )
    lambda_away = (
        float(league_row["away_avg"])
        * float(away_row["away_attack_strength"])
        * float(home_row["home_defense_strength"])
        * total_goals_scale
    )

    lambda_home = float(np.clip(lambda_home, 0.20, 3.80))
    lambda_away = float(np.clip(lambda_away, 0.20, 3.20))

    mat = _score_matrix(lambda_home, lambda_away, max_goals=max_goals)
    home_prob, draw_prob, away_prob = _match_probs(mat)

    return {
        "lambda_home": lambda_home,
        "lambda_away": lambda_away,
        "matrix": mat,
        "match_odds_home": home_prob,
        "match_odds_draw": draw_prob,
        "match_odds_away": away_prob,
        "btts_yes": _btts_yes_prob(mat),
        "goals_ou_over_2_5": _over_prob(mat, 2.5),
        "goals_ou_under_2_5": _under_prob(mat, 2.5),
        "goals_ou_over_3_5": _over_prob(mat, 3.5),
        "goals_ou_under_3_5": _under_prob(mat, 3.5),
        "goals_ou_over_4_5": _over_prob(mat, 4.5),
        "goals_ou_under_4_5": _under_prob(mat, 4.5),
    }


def predict_market_probability(
    model: dict,
    league: str,
    home_team: str,
    away_team: str,
    market_id: str,
) -> float:
    dist = predict_fixture_distribution(model, league, home_team, away_team)
    if market_id in dist:
        return float(np.clip(dist[market_id], 0.02, 0.98))
    return 0.50
```

---

## Archivo: `src/betbotpro/models/match_odds_model.py`

```python
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from betbotpro.models.goals_poisson import predict_fixture_distribution


def fit_match_odds_model(historical_df: pd.DataFrame, goals_model: dict) -> dict:
    required = ["league", "home", "away", "goals_home", "goals_away"]
    missing = [c for c in required if c not in historical_df.columns]
    if missing:
        raise ValueError(f"historical_df no tiene columnas requeridas: {missing}")

    records = []
    for _, row in historical_df.iterrows():
        dist = predict_fixture_distribution(
            goals_model,
            league=str(row["league"]),
            home_team=str(row["home"]),
            away_team=str(row["away"]),
        )
        records.append({
            "p_home": float(dist["match_odds_home"]),
            "p_draw": float(dist["match_odds_draw"]),
            "p_away": float(dist["match_odds_away"]),
            "y_home": 1 if float(row["goals_home"]) > float(row["goals_away"]) else 0,
            "y_draw": 1 if float(row["goals_home"]) == float(row["goals_away"]) else 0,
            "y_away": 1 if float(row["goals_home"]) < float(row["goals_away"]) else 0,
        })
    df = pd.DataFrame(records)
    avg_pred = df[["p_home", "p_draw", "p_away"]].mean()
    avg_true = df[["y_home", "y_draw", "y_away"]].mean()

    def scale(pred_col, true_col):
        denom = float(avg_pred[pred_col]) if float(avg_pred[pred_col]) > 1e-8 else 1.0
        return float(np.clip(float(avg_true[true_col]) / denom, 0.65, 1.35))

    return {
        "kind": "scaled_poisson_match_odds",
        "home_scale": scale("p_home", "y_home"),
        "draw_scale": scale("p_draw", "y_draw"),
        "away_scale": scale("p_away", "y_away"),
    }


def predict_match_odds_probabilities(model: dict, goals_model: dict, league: str, home_team: str, away_team: str) -> dict:
    dist = predict_fixture_distribution(goals_model, league=league, home_team=home_team, away_team=away_team)
    raw = np.array([
        float(dist["match_odds_home"]) * float(model.get("home_scale", 1.0)),
        float(dist["match_odds_draw"]) * float(model.get("draw_scale", 1.0)),
        float(dist["match_odds_away"]) * float(model.get("away_scale", 1.0)),
    ], dtype=float)
    raw = np.clip(raw, 1e-8, None)
    norm = raw / raw.sum()

    draw = float(np.clip(norm[1], 0.05, 0.42))
    residual = max(1.0 - draw, 1e-8)
    home_away = norm[[0, 2]]
    home_away = home_away / home_away.sum()
    home = float(residual * home_away[0])
    away = float(residual * home_away[1])

    return {
        "match_odds_home": home,
        "match_odds_draw": draw,
        "match_odds_away": away,
        "draw_no_bet_home": home / max(home + away, 1e-8),
        "draw_no_bet_away": away / max(home + away, 1e-8),
    }


def save_match_odds_model(model: dict, path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(model, ensure_ascii=False, indent=2), encoding="utf-8")


def load_match_odds_model(path: str | Path) -> dict:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"No existe match_odds model: {path}")
    return json.loads(path.read_text(encoding="utf-8"))

```

---

## Archivo: `src/betbotpro/models/model_store.py`

```python
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from betbotpro.config import SETTINGS


def build_manifest(**artifacts: Any) -> dict:
    return {
        "project": SETTINGS.project_name,
        "version": "4.1.0",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "artifacts": artifacts,
    }


def save_manifest(manifest: dict, path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")


def load_manifest(path: str | Path) -> dict:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"No existe manifest: {path}")
    return json.loads(path.read_text(encoding="utf-8"))

```

---

## Archivo: `src/betbotpro/strategy/__init__.py`

```python

```

---

## Archivo: `src/betbotpro/strategy/market_state.py`

```python
from __future__ import annotations

from pathlib import Path

import pandas as pd


def market_state_path(base: str = "artifacts") -> Path:
    return Path(base) / "market_state" / "market_state.csv"


def load_market_state(base: str = "artifacts") -> pd.DataFrame:
    path = market_state_path(base)
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)

```

---

## Archivo: `src/betbotpro/strategy/parlay.py`

```python
"""Parlay kept as optional future module."""

```

---

## Archivo: `src/betbotpro/strategy/risk.py`

```python
from __future__ import annotations

import pandas as pd


def cap_stake(
    bankroll: float,
    max_stake_pct: float = 0.01,
    min_stake: float = 0.01,
    round_to: int = 2,
) -> float:
    bankroll = float(bankroll or 0.0)
    max_stake_pct = float(max_stake_pct or 0.0)
    if bankroll <= 0 or max_stake_pct <= 0:
        return 0.0
    return round(max(bankroll * max_stake_pct, min_stake), round_to)


def apply_flat_risk(
    picks_df: pd.DataFrame,
    bankroll: float = 250.0,
    max_stake_pct: float = 0.01,
) -> pd.DataFrame:
    if picks_df is None or picks_df.empty:
        return pd.DataFrame()

    df = picks_df.copy()
    flat_stake = cap_stake(bankroll=bankroll, max_stake_pct=max_stake_pct)
    df["stake"] = flat_stake
    df["bankroll"] = float(bankroll)
    df["max_stake_pct"] = float(max_stake_pct)
    return df

```

---

## Archivo: `src/betbotpro/strategy/selector.py`

```python
from __future__ import annotations

import pandas as pd


MAX_ALLOWED_ODDS = 4.20


def _is_conflicting_with_selected(row: pd.Series, selected: list[dict]) -> bool:
    fixture_id = row.get("fixture_id")
    for s in selected:
        if s.get("fixture_id") == fixture_id:
            return True
    return False


def _is_temporarily_blocked(row: pd.Series) -> bool:
    market_id = str(row.get("market_id", ""))
    odds = pd.to_numeric(row.get("odds"), errors="coerce")

    if pd.notna(odds):
        if odds < float(row.get("policy_min_odds", 1.01) or 1.01):
            return True
        if odds > float(row.get("policy_max_odds", MAX_ALLOWED_ODDS) or MAX_ALLOWED_ODDS):
            return True
        if market_id in {"goals_ou_over_4_5", "goals_ou_under_4_5"}:
            return True
        if market_id == "goals_ou_over_3_5" and odds > 3.45:
            return True
        if market_id == "match_odds_draw" and odds > 3.60:
            return True
    return False


def _legacy_select(df: pd.DataFrame, limit: int) -> pd.DataFrame:
    if "selection_score" in df.columns:
        return df.sort_values("selection_score", ascending=False).head(limit).reset_index(drop=True)
    return df.head(limit).reset_index(drop=True)


def select_top_candidates(
    candidates_df: pd.DataFrame,
    min_edge: float = 0.01,
    min_ev: float = 0.01,
    max_picks: int = 3,
    max_per_family: int = 2,
    max_per_fixture: int = 1,
    limit: int | None = None,
) -> pd.DataFrame:
    if candidates_df is None or candidates_df.empty:
        return pd.DataFrame()

    df = candidates_df.copy()

    required = {"edge", "ev", "odds", "model_prob"}
    if not required.issubset(df.columns):
        return _legacy_select(df, limit or max_picks)

    numeric_cols = [
        "edge", "ev", "odds", "model_prob", "brier", "calibration_error", "roi",
        "positive_window_rate", "objective_score", "policy_min_edge", "policy_min_ev",
        "policy_min_model_prob", "policy_min_odds", "policy_max_odds", "window_brier_std",
    ]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df.get(col), errors="coerce")

    df = df.dropna(subset=["edge", "ev", "odds", "model_prob"])

    if "league_supported" in df.columns:
        df = df[df["league_supported"] == True].copy()

    if "model_coverage_ok" in df.columns:
        df = df[df["model_coverage_ok"] == True].copy()

    if "live_enabled" in df.columns:
        df = df[df["live_enabled"] == True].copy()

    df = df[(df["odds"] > 1.01) & (df["odds"] <= MAX_ALLOWED_ODDS)].copy()

    effective_min_edge = float(df["policy_min_edge"].dropna().median()) if "policy_min_edge" in df.columns and df["policy_min_edge"].notna().any() else float(min_edge)
    effective_min_ev = float(df["policy_min_ev"].dropna().median()) if "policy_min_ev" in df.columns and df["policy_min_ev"].notna().any() else float(min_ev)
    effective_min_model_prob = float(df["policy_min_model_prob"].dropna().median()) if "policy_min_model_prob" in df.columns and df["policy_min_model_prob"].notna().any() else 0.50
    effective_min_market_roi = float(df["policy_min_market_roi"].dropna().median()) if "policy_min_market_roi" in df.columns and df["policy_min_market_roi"].notna().any() else -0.05
    effective_min_odds = float(df["policy_min_odds"].dropna().median()) if "policy_min_odds" in df.columns and df["policy_min_odds"].notna().any() else 1.01
    effective_allowed_leagues: set[str] | None = None
    if "policy_allowed_leagues" in df.columns and df["policy_allowed_leagues"].notna().any():
        league_tokens: list[str] = []
        for raw in df["policy_allowed_leagues"].dropna().astype(str).tolist():
            league_tokens.extend([token.strip() for token in raw.split("|") if token.strip()])
        if league_tokens:
            effective_allowed_leagues = set(league_tokens)

    effective_market_scope = None
    if "policy_market_scope" in df.columns and df["policy_market_scope"].notna().any():
        scope_counts = df["policy_market_scope"].astype(str).value_counts()
        if not scope_counts.empty:
            top_scope = str(scope_counts.index[0])
            if top_scope != "all":
                effective_market_scope = top_scope

    base_df = df.copy()

    def _apply_policy_filters(source_df: pd.DataFrame, min_edge_value: float, min_ev_value: float, min_model_prob_value: float, min_market_roi_value: float, calibration_cap: float, brier_cap: float) -> pd.DataFrame:
        filtered = source_df.copy()
        filtered = filtered[(filtered["odds"] >= effective_min_odds) & (filtered["edge"] >= min_edge_value) & (filtered["ev"] >= min_ev_value) & (filtered["model_prob"] >= min_model_prob_value)].copy()
        if effective_market_scope is not None and "market_id" in filtered.columns:
            filtered = filtered[filtered["market_id"].astype(str) == effective_market_scope].copy()
        if effective_allowed_leagues is not None and "league" in filtered.columns:
            filtered = filtered[filtered["league"].astype(str).isin(effective_allowed_leagues)].copy()
        if "roi" in filtered.columns:
            filtered = filtered[pd.to_numeric(filtered["roi"], errors="coerce").fillna(0.0) >= min_market_roi_value].copy()
        if "brier" in filtered.columns:
            filtered = filtered[filtered["brier"].fillna(0.99) <= brier_cap].copy()
        if "calibration_error" in filtered.columns:
            filtered = filtered[filtered["calibration_error"].fillna(0.99) <= calibration_cap].copy()
        return filtered

    df = _apply_policy_filters(
        base_df,
        min_edge_value=effective_min_edge,
        min_ev_value=effective_min_ev,
        min_model_prob_value=effective_min_model_prob,
        min_market_roi_value=effective_min_market_roi,
        calibration_cap=0.14,
        brier_cap=0.30,
    )
    selection_mode = "strict"

    if df.empty:
        relaxed_min_edge = min(effective_min_edge, 0.01) if effective_min_edge > 0 else effective_min_edge
        relaxed_min_ev = min(effective_min_ev, 0.01) if effective_min_ev > 0 else effective_min_ev
        relaxed_min_model_prob = max(0.50, effective_min_model_prob - 0.04)
        relaxed_min_market_roi = min(effective_min_market_roi, -0.05)
        df = _apply_policy_filters(
            base_df,
            min_edge_value=relaxed_min_edge,
            min_ev_value=relaxed_min_ev,
            min_model_prob_value=relaxed_min_model_prob,
            min_market_roi_value=relaxed_min_market_roi,
            calibration_cap=0.18,
            brier_cap=0.34,
        )
        selection_mode = "live_flex"

    if df.empty:
        return pd.DataFrame()

    df["market_roi"] = pd.to_numeric(df.get("roi", 0.0), errors="coerce").fillna(0.0)
    df["positive_window_rate"] = pd.to_numeric(df.get("positive_window_rate", 0.0), errors="coerce").fillna(0.0)
    df["brier"] = pd.to_numeric(df.get("brier", 0.25), errors="coerce").fillna(0.25)
    df["calibration_error"] = pd.to_numeric(df.get("calibration_error", 0.10), errors="coerce").fillna(0.10)
    df["objective_score"] = pd.to_numeric(df.get("objective_score", 0.0), errors="coerce").fillna(0.0)
    df["window_brier_std"] = pd.to_numeric(df.get("window_brier_std", 0.0), errors="coerce").fillna(0.0)

    df["selection_mode"] = selection_mode

    df["score"] = (
        (df["ev"] * 0.30)
        + (df["edge"] * 0.22)
        + (df["market_roi"] * 0.18)
        + (df["positive_window_rate"] * 0.12)
        + ((1.0 - df["brier"]) * 0.08)
        + (df["objective_score"] * 0.04)
        + ((1.0 / df["odds"]) * 0.06)
        - (df["calibration_error"] * 0.10)
        - (df["window_brier_std"] * 0.06)
    )

    df = df.sort_values(["score", "ev", "edge"], ascending=[False, False, False]).reset_index(drop=True)

    selected_rows: list[dict] = []
    family_counts: dict[str, int] = {}
    fixture_counts: dict[str, int] = {}

    effective_max = int(limit or max_picks)

    for _, row in df.iterrows():
        if _is_temporarily_blocked(row):
            continue

        family = str(row.get("family", "unknown"))
        fixture_id = str(row.get("fixture_id", "unknown"))

        if family_counts.get(family, 0) >= max_per_family:
            continue
        if fixture_counts.get(fixture_id, 0) >= max_per_fixture:
            continue
        if _is_conflicting_with_selected(row, selected_rows):
            continue

        selected_rows.append(row.to_dict())
        family_counts[family] = family_counts.get(family, 0) + 1
        fixture_counts[fixture_id] = fixture_counts.get(fixture_id, 0) + 1

        if len(selected_rows) >= effective_max:
            break

    if not selected_rows:
        return pd.DataFrame()

    return pd.DataFrame(selected_rows).reset_index(drop=True)

```

---

## Archivo: `src/betbotpro/strategy/value.py`

```python
from __future__ import annotations


def implied_probability(odds: float) -> float:
    return 0.0 if odds <= 0 else 1.0 / odds


def edge(probability: float, odds: float) -> float:
    return probability - implied_probability(odds)


def expected_value(probability: float, odds: float) -> float:
    return (probability * odds) - 1.0

```

---

## Archivo: `src/betbotpro/utils/__init__.py`

```python

```

---

## Archivo: `src/betbotpro/utils/frames.py`

```python
"""Helpers de DataFrame/schema. TODO."""

```

---

## Archivo: `src/betbotpro/utils/io.py`

```python
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import joblib
import pandas as pd


def ensure_dir(path: str | Path) -> Path:
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


def read_csv(path: str | Path, parse_dates: list[str] | None = None) -> pd.DataFrame:
    return pd.read_csv(path, parse_dates=parse_dates)


def write_csv(df: pd.DataFrame, path: str | Path) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)


def save_json(data: dict[str, Any], path: str | Path) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def load_json(path: str | Path, default: dict[str, Any] | None = None) -> dict[str, Any]:
    p = Path(path)
    if not p.exists():
        return default or {}
    try:
        with open(p, encoding="utf-8") as f:
            payload = json.load(f)
            return payload if isinstance(payload, dict) else (default or {})
    except Exception:
        return default or {}


def save_model(obj: Any, path: str | Path) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(obj, path)


def load_model(path: str | Path) -> Any:
    return joblib.load(path)

```

---

## Archivo: `src/betbotpro/utils/logging.py`

```python
from __future__ import annotations

import logging


def setup_logging(level: int = logging.INFO) -> None:
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )

```

---

## Archivo: `src/betbotpro/utils/notify.py`

```python
from __future__ import annotations

import os
from pathlib import Path
from typing import Mapping, Optional

import pandas as pd
import requests
from dotenv import load_dotenv


load_dotenv(Path(".env"))


def _get_env(name: str, default: Optional[str] = None) -> Optional[str]:
    value = os.getenv(name)
    if value is None or value == "":
        return default
    return value


def telegram_enabled() -> bool:
    bot_token = _get_env("TELEGRAM_BOT_TOKEN")
    chat_id = _get_env("TELEGRAM_CHAT_ID")
    return bool(bot_token and chat_id)


def _format_market_name(row: pd.Series) -> str:
    family = str(row.get("family", ""))
    selection_key = str(row.get("selection_key", ""))
    line = row.get("line", None)

    if family == "goals_ou":
        if pd.notna(line):
            side = "Over" if selection_key == "over" else "Under"
            return f"{side} {line} Goals"
        return "Goals O/U"

    if family == "match_odds":
        mapping = {
            "home": "Home Win",
            "draw": "Draw",
            "away": "Away Win",
        }
        return mapping.get(selection_key, "Match Odds")

    if family == "draw_no_bet":
        mapping = {
            "home": "Home Draw No Bet",
            "away": "Away Draw No Bet",
        }
        return mapping.get(selection_key, "Draw No Bet")

    if family == "btts":
        return "Both Teams To Score"

    if family == "corners_ou":
        if pd.notna(line):
            side = "Over" if selection_key == "over" else "Under"
            return f"{side} {line} Corners"
        return "Corners O/U"

    return str(row.get("market_id", "unknown"))


def _format_kickoff(raw_value) -> str:
    if pd.isna(raw_value):
        return "-"
    try:
        dt = pd.to_datetime(raw_value, utc=True)
        return dt.strftime("%Y-%m-%d %H:%M UTC")
    except Exception:
        return str(raw_value)


def _coerce_row(data: Mapping | pd.Series | dict) -> pd.Series:
    if isinstance(data, pd.Series):
        return data
    return pd.Series(dict(data))


def _build_pick_message(row: pd.Series) -> str:
    home_team = str(row.get("home_team", "Home"))
    away_team = str(row.get("away_team", "Away"))
    league = str(row.get("league", "-"))
    kickoff = _format_kickoff(row.get("kickoff_utc", ""))
    market_name = _format_market_name(row)

    odds = float(row.get("odds", 0) or 0)
    model_prob = float(row.get("model_prob", 0) or 0)
    implied_prob = float(row.get("implied_prob", 0) or 0)
    edge = float(row.get("edge", 0) or 0)
    ev = float(row.get("ev", 0) or 0)
    stake = row.get("stake", "")

    return (
        f"🔥 {home_team} vs {away_team}\n"
        f"🏆 {league}\n"
        f"🕒 {kickoff}\n\n"
        f"Mercado: {market_name}\n"
        f"Cuota: {odds:.2f}\n"
        f"Prob modelo: {model_prob * 100:.2f}%\n"
        f"Prob implícita: {implied_prob * 100:.2f}%\n"
        f"Edge: {edge * 100:.2f}%\n"
        f"EV: {ev:.4f}\n"
        f"Stake: {stake}"
    )


def format_pick_message(row: Mapping | pd.Series | dict) -> str:
    return _build_pick_message(_coerce_row(row))


def send_telegram_message(text: str) -> dict:
    bot_token = _get_env("TELEGRAM_BOT_TOKEN")
    chat_id = _get_env("TELEGRAM_CHAT_ID")

    if not bot_token or not chat_id:
        return {"ok": False, "reason": "telegram_env_missing"}

    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
    }

    resp = requests.post(url, json=payload, timeout=20)
    try:
        data = resp.json()
    except Exception:
        data = {"ok": False, "status_code": resp.status_code, "text": resp.text}

    return data


def send_pick_notifications(picks_df: pd.DataFrame) -> list[dict]:
    if picks_df is None or picks_df.empty:
        return []

    results = []
    for _, row in picks_df.iterrows():
        msg = _build_pick_message(row)
        results.append(send_telegram_message(msg))
    return results

```

---

## Archivo: `src/betbotpro/utils/progress.py`

```python
from __future__ import annotations

import logging
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from rich.console import Console


@dataclass
class TrainProgressReporter:
    total_phases: int = 6
    console: Console = field(default_factory=Console)
    logger: logging.Logger = field(default_factory=lambda: logging.getLogger("betbotpro.progress"))
    log_path: Path | None = None
    start_time: float = field(default_factory=time.perf_counter)
    current_phase: int = 0
    current_phase_name: str = ""
    phase_start_time: float = field(default_factory=time.perf_counter)

    def _elapsed(self) -> float:
        return time.perf_counter() - self.start_time

    def _phase_elapsed(self) -> float:
        return time.perf_counter() - self.phase_start_time

    @staticmethod
    def _fmt_seconds(seconds: float) -> str:
        seconds = max(0, int(seconds))
        mins, sec = divmod(seconds, 60)
        hours, mins = divmod(mins, 60)
        if hours:
            return f"{hours:02d}:{mins:02d}:{sec:02d}"
        return f"{mins:02d}:{sec:02d}"

    def _emit(self, message: str) -> None:
        self.console.print(message)
        self.logger.info(message.replace("[", "").replace("]", ""))
        if self.log_path is not None:
            self.log_path.parent.mkdir(parents=True, exist_ok=True)
            with self.log_path.open("a", encoding="utf-8") as fh:
                fh.write(message + "\n")

    def phase(self, idx: int, name: str, detail: str | None = None) -> None:
        self.current_phase = idx
        self.current_phase_name = name
        self.phase_start_time = time.perf_counter()
        prefix = f"[cyan][{idx}/{self.total_phases}][/cyan] {name}"
        if detail:
            prefix += f" — {detail}"
        prefix += f" | elapsed {self._fmt_seconds(self._elapsed())}"
        self._emit(prefix)

    def update(self, label: str, current: int | None = None, total: int | None = None, extra: dict[str, Any] | None = None) -> None:
        msg = f"[blue]{label}[/blue]"
        if current is not None and total is not None and total > 0:
            pct = current / total
            phase_elapsed = self._phase_elapsed()
            eta = (phase_elapsed / max(current, 1)) * (total - current) if current > 0 else 0.0
            msg += f" {current}/{total} ({pct:.0%}) | phase {self._fmt_seconds(phase_elapsed)} | ETA {self._fmt_seconds(eta)}"
        if extra:
            extras = " | ".join(f"{k}={v}" for k, v in extra.items())
            if extras:
                msg += f" | {extras}"
        self._emit(msg)

    def done(self, detail: str | None = None) -> None:
        msg = f"[green]Hecho[/green] | total {self._fmt_seconds(self._elapsed())}"
        if detail:
            msg += f" | {detail}"
        self._emit(msg)

```

---

## Archivo: `src/betbotpro/utils/time.py`

```python
"""Utilidades temporales. TODO."""

```

---

## Archivo: `src/betbotpro/validation/__init__.py`

```python

```

---

## Archivo: `src/betbotpro/validation/market_evaluator.py`

```python
from __future__ import annotations

from typing import List

import numpy as np
import pandas as pd

from betbotpro.markets.registry import build_market_registry
from betbotpro.markets.targets import build_target_for_market_row
from betbotpro.validation.metrics import summarize_binary_metrics
from betbotpro.validation.thresholds import decide_operational_status, decide_quality_status
from betbotpro.validation.walkforward import build_walkforward_windows, split_window


def _safe_series(df: pd.DataFrame, col: str, default: float = 0.0) -> pd.Series:
    alt_cols = {
        "FTHG": ["FTHG", "goals_home"],
        "FTAG": ["FTAG", "goals_away"],
        "HC": ["HC", "corners_home"],
        "AC": ["AC", "corners_away"],
    }
    for candidate in alt_cols.get(col, [col]):
        if candidate in df.columns:
            return pd.to_numeric(df[candidate], errors="coerce").fillna(default)
    return pd.Series(default, index=df.index, dtype=float)


def _heuristic_probability(df: pd.DataFrame, market_row: pd.Series) -> np.ndarray:
    family = str(market_row["family"])
    selection_key = str(market_row["selection_key"])
    line = market_row.get("line", np.nan)

    home_goals = _safe_series(df, "FTHG")
    away_goals = _safe_series(df, "FTAG")
    total_goals = home_goals + away_goals

    if family == "goals_ou":
        threshold = float(line)
        base = 1 / (1 + np.exp(-(total_goals - threshold)))
        if selection_key == "under":
            base = 1 - base
        return np.clip(base, 0.02, 0.98)

    if family == "btts":
        both = ((home_goals > 0) & (away_goals > 0)).astype(float)
        base = 0.35 + 0.45 * both
        return np.clip(base, 0.02, 0.98)

    if family == "match_odds":
        gd = (home_goals - away_goals).fillna(0)
        if selection_key == "home":
            base = 1 / (1 + np.exp(-gd))
        elif selection_key == "away":
            base = 1 / (1 + np.exp(gd))
        else:
            base = np.exp(-np.abs(gd))
        return np.clip(base, 0.02, 0.98)

    if family == "draw_no_bet":
        gd = (home_goals - away_goals).fillna(0)
        if selection_key == "home":
            base = 1 / (1 + np.exp(-gd))
        else:
            base = 1 / (1 + np.exp(gd))
        return np.clip(base, 0.02, 0.98)

    if family == "corners_ou":
        home_corners = _safe_series(df, "HC")
        away_corners = _safe_series(df, "AC")
        total_corners = home_corners + away_corners
        threshold = float(line)
        base = 1 / (1 + np.exp(-(total_corners - threshold)))
        if selection_key == "under":
            base = 1 - base
        return np.clip(base, 0.02, 0.98)

    return np.full(len(df), 0.5)


def evaluate_markets(historical_df: pd.DataFrame) -> pd.DataFrame:
    registry = pd.DataFrame(build_market_registry())
    windows = build_walkforward_windows(historical_df)
    rows: List[dict] = []

    for _, market_row in registry.iterrows():
        all_true = []
        all_prob = []

        for window in windows:
            _train_df, valid_df = split_window(historical_df, window)
            if valid_df.empty:
                continue

            y_true = build_target_for_market_row(valid_df, market_row)
            y_prob = _heuristic_probability(valid_df, market_row)

            all_true.extend(list(y_true.astype(float)))
            all_prob.extend(list(np.asarray(y_prob, dtype=float)))

        metrics = summarize_binary_metrics(all_true, all_prob)
        metrics["n_windows"] = len(windows)

        quality_status = decide_quality_status(metrics)
        operational_status = decide_operational_status(quality_status, str(market_row["family"]))

        rows.append({
            "market_id": market_row["market_id"],
            "family": market_row["family"],
            "selection_key": market_row["selection_key"],
            "line": market_row["line"],
            "quality_status": quality_status,
            "operational_status": operational_status,
            "live_enabled": operational_status == "live_enabled",
            "sample_size_validation": metrics["sample_size_validation"],
            "brier": metrics["brier"],
            "log_loss": metrics["log_loss"],
            "hit_rate": metrics["hit_rate"],
            "calibration_error": metrics["calibration_error"],
            "n_windows": metrics["n_windows"],
            "notes": "walk-forward heurístico inicial v4.1",
        })

    return pd.DataFrame(rows)

```

---

## Archivo: `src/betbotpro/validation/market_state_builder.py`

```python
from __future__ import annotations

import pandas as pd


BASE_COLUMNS = [
    "market_id",
    "family",
    "selection_key",
    "line",
    "quality_status",
    "operational_status",
    "live_enabled",
    "sample_size_validation",
    "brier",
    "log_loss",
    "hit_rate",
    "calibration_error",
    "n_windows",
    "roi",
    "profit",
    "positive_window_rate",
    "max_drawdown",
    "window_brier_std",
    "objective_score",
    "best_variant",
    "best_calibration_method",
    "policy_name",
    "policy_min_edge",
    "policy_min_ev",
    "policy_min_model_prob",
    "policy_min_odds",
    "policy_max_odds",
    "policy_market_scope",
    "policy_league_filter_mode",
    "policy_allowed_leagues",
    "notes",
]


def build_empty_market_state() -> pd.DataFrame:
    return pd.DataFrame(columns=BASE_COLUMNS)


def build_market_state(validation_df: pd.DataFrame) -> pd.DataFrame:
    if validation_df is None or validation_df.empty:
        return build_empty_market_state()

    existing = [c for c in BASE_COLUMNS if c in validation_df.columns]
    out = validation_df[existing].copy()
    return out.sort_values(["family", "market_id"]).reset_index(drop=True)

```

---

## Archivo: `src/betbotpro/validation/metrics.py`

```python
from __future__ import annotations

from typing import Dict

import numpy as np


def binary_brier(y_true, y_prob) -> float:
    y_true = np.asarray(y_true, dtype=float)
    y_prob = np.asarray(y_prob, dtype=float)
    if len(y_true) == 0:
        return float("nan")
    return float(np.mean((y_prob - y_true) ** 2))


def binary_log_loss(y_true, y_prob, eps: float = 1e-12) -> float:
    y_true = np.asarray(y_true, dtype=float)
    y_prob = np.asarray(y_prob, dtype=float)
    if len(y_true) == 0:
        return float("nan")
    y_prob = np.clip(y_prob, eps, 1 - eps)
    return float(-np.mean(y_true * np.log(y_prob) + (1 - y_true) * np.log(1 - y_prob)))


def hit_rate(y_true, y_prob, threshold: float = 0.5) -> float:
    y_true = np.asarray(y_true, dtype=float)
    y_prob = np.asarray(y_prob, dtype=float)
    if len(y_true) == 0:
        return float("nan")
    y_pred = (y_prob >= threshold).astype(int)
    return float(np.mean(y_pred == y_true))


def calibration_error(y_true, y_prob, bins: int = 10) -> float:
    y_true = np.asarray(y_true, dtype=float)
    y_prob = np.asarray(y_prob, dtype=float)
    if len(y_true) == 0:
        return float("nan")

    edges = np.linspace(0.0, 1.0, bins + 1)
    total = 0.0

    for i in range(bins):
        lo, hi = edges[i], edges[i + 1]
        if i == bins - 1:
            mask = (y_prob >= lo) & (y_prob <= hi)
        else:
            mask = (y_prob >= lo) & (y_prob < hi)

        if not np.any(mask):
            continue

        avg_prob = float(np.mean(y_prob[mask]))
        avg_true = float(np.mean(y_true[mask]))
        weight = float(np.mean(mask))
        total += abs(avg_prob - avg_true) * weight

    return float(total)


def summarize_binary_metrics(y_true, y_prob) -> Dict[str, float]:
    return {
        "sample_size_validation": int(len(y_true)),
        "brier": binary_brier(y_true, y_prob),
        "log_loss": binary_log_loss(y_true, y_prob),
        "hit_rate": hit_rate(y_true, y_prob),
        "calibration_error": calibration_error(y_true, y_prob),
    }

```

---

## Archivo: `src/betbotpro/validation/thresholds.py`

```python
from __future__ import annotations


DEFAULT_THRESHOLDS = {
    "min_sample_size_validation": 250,
    "max_brier": 0.26,
    "max_log_loss": 0.62,
    "max_calibration_error": 0.10,
    "min_windows": 3,
}


def decide_quality_status(metrics: dict) -> str:
    n = int(metrics.get("sample_size_validation", 0) or 0)
    brier = float(metrics.get("brier", 999))
    log_loss = float(metrics.get("log_loss", 999))
    cal = float(metrics.get("calibration_error", 999))
    n_windows = int(metrics.get("n_windows", 0) or 0)

    if n < DEFAULT_THRESHOLDS["min_sample_size_validation"]:
        return "training"

    if n_windows < DEFAULT_THRESHOLDS["min_windows"]:
        return "training"

    if (
        brier <= DEFAULT_THRESHOLDS["max_brier"]
        and log_loss <= DEFAULT_THRESHOLDS["max_log_loss"]
        and cal <= DEFAULT_THRESHOLDS["max_calibration_error"]
    ):
        return "validated"

    return "training"


def decide_operational_status(quality_status: str, family: str | None = None) -> str:
    if quality_status != "validated":
        return "live_blocked"

    if family == "corners_ou":
        return "live_blocked"

    return "live_enabled"

```

---

## Archivo: `src/betbotpro/validation/walkforward.py`

```python
from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple

import pandas as pd


@dataclass
class WalkForwardWindow:
    train_start: pd.Timestamp
    train_end: pd.Timestamp
    valid_start: pd.Timestamp
    valid_end: pd.Timestamp


def _find_date_col(df: pd.DataFrame) -> str:
    for c in ["Date", "date", "match_date", "kickoff", "kickoff_utc"]:
        if c in df.columns:
            return c
    raise ValueError("No se encontró columna de fecha")


def _parse_dates(series: pd.Series) -> pd.Series:
    s = series.astype(str)

    iso_mask = s.str.match(r"^\d{4}-\d{2}-\d{2}$", na=False)
    out = pd.Series(pd.NaT, index=series.index, dtype="datetime64[ns]")

    if iso_mask.any():
        out.loc[iso_mask] = pd.to_datetime(
            s.loc[iso_mask],
            errors="coerce",
            format="%Y-%m-%d",
        )

    if (~iso_mask).any():
        out.loc[~iso_mask] = pd.to_datetime(
            s.loc[~iso_mask],
            errors="coerce",
            dayfirst=True,
        )

    return out


def _prepare_dates(df: pd.DataFrame, date_col: str | None = None) -> tuple[pd.DataFrame, str]:
    out = df.copy()
    dc = date_col or _find_date_col(out)
    out[dc] = _parse_dates(out[dc])
    out = out.dropna(subset=[dc]).sort_values(dc).reset_index(drop=True)
    return out, dc


def build_walkforward_windows(
    df: pd.DataFrame,
    date_col: str | None = None,
    train_days: int = 365 * 2,
    valid_days: int = 120,
    step_days: int = 120,
    min_train_rows: int = 300,
    min_valid_rows: int = 80,
) -> List[WalkForwardWindow]:
    df, dc = _prepare_dates(df, date_col)
    if df.empty:
        return []

    min_date = df[dc].min()
    max_date = df[dc].max()
    cursor = min_date + pd.Timedelta(days=train_days)

    windows: List[WalkForwardWindow] = []

    while cursor + pd.Timedelta(days=valid_days) <= max_date:
        train_start = cursor - pd.Timedelta(days=train_days)
        train_end = cursor
        valid_start = cursor
        valid_end = cursor + pd.Timedelta(days=valid_days)

        train_mask = (df[dc] >= train_start) & (df[dc] < train_end)
        valid_mask = (df[dc] >= valid_start) & (df[dc] < valid_end)

        if train_mask.sum() >= min_train_rows and valid_mask.sum() >= min_valid_rows:
            windows.append(
                WalkForwardWindow(
                    train_start=train_start,
                    train_end=train_end,
                    valid_start=valid_start,
                    valid_end=valid_end,
                )
            )

        cursor = cursor + pd.Timedelta(days=step_days)

    return windows


def split_window(
    df: pd.DataFrame,
    window: WalkForwardWindow,
    date_col: str | None = None,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    df, dc = _prepare_dates(df, date_col)

    train_df = df[(df[dc] >= window.train_start) & (df[dc] < window.train_end)].copy()
    valid_df = df[(df[dc] >= window.valid_start) & (df[dc] < window.valid_end)].copy()

    return train_df, valid_df

```
