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
