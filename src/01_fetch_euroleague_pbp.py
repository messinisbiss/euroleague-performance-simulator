from pathlib import Path
from euroleague_api.play_by_play_data import PlayByPlay

SEASON = 2024

pbp = PlayByPlay()

games = pbp.get_gamecodes_season(SEASON)
rs_games = games[games["Phase"] == "RS"].copy()

output_dir = Path("../data/processed")
output_dir.mkdir(parents=True, exist_ok=True)

rs_games.to_csv(output_dir / "selected_games.csv", index=False)

print(rs_games.head())
print(rs_games.columns)
print(len(rs_games))
print(f"Saved {len(rs_games)} regular season games to {output_dir / 'selected_games.csv'}")