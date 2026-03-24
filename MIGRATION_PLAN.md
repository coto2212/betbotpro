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
