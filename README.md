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
