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
