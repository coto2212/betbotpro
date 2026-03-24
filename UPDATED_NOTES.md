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
