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
