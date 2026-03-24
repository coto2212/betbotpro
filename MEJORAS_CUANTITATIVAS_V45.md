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
