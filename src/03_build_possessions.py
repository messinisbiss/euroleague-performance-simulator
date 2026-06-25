from pathlib import Path
import pandas as pd
from euroleague_api.play_by_play_data import PlayByPlay


class Team:
    def __init__(self, code):
        self.code = code
        self.possessions = 0

    def add_possession(self):
        self.possessions += 1


def calculate_game_possessions(df, home_code, away_code):
    team_objects = {
        home_code: Team(home_code),
        away_code: Team(away_code)
    }

    def other_team(team):
        other_code = away_code if team.code == home_code else home_code
        return team_objects[other_code]

    current_offence = None

    for i in range(len(df)):
        current_play = df.iloc[i]["PLAYTYPE"]
        current_team = df.iloc[i]["CODETEAM"]

        if current_play == "JB" and current_team in team_objects:
            current_offence = team_objects[current_team]
            continue

        if current_offence is None:
            continue

        if current_play in ["D", "TO", "2FGM", "3FGM"]:
            current_offence.add_possession()

            if current_play == "D" and current_team in team_objects:
                current_offence = team_objects[current_team]
            else:
                current_offence = other_team(current_offence)

    return {
        home_code: team_objects[home_code].possessions,
        away_code: team_objects[away_code].possessions
    }


SEASON = 2024

pbp = PlayByPlay()

input_path = Path("../data/processed/selected_games.csv")
output_path = Path("../data/processed/season_possessions.txt")
output_path.parent.mkdir(parents=True, exist_ok=True)

selected_games = pd.read_csv(input_path)

lines = []

for _, game in selected_games.iterrows():
    game_code = int(game["gameCode"])
    home_code = game["homecode"]
    away_code = game["awaycode"]

    df = pbp.get_game_play_by_play_data(
        season=SEASON,
        gamecode=game_code,
        include_ishometeam=True
    )

    possessions = calculate_game_possessions(df, home_code, away_code)

    line = (
        f"Game {game_code}: "
        f"{home_code} possessions = {possessions[home_code]}, "
        f"{away_code} possessions = {possessions[away_code]}"
    )

    print(line)
    lines.append(line)

output_path.write_text("\n".join(lines), encoding="utf-8")

print(f"\nSaved possession report to {output_path}")