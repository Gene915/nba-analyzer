from nba_api.stats.endpoints import leaguedashteamstats, leaguegamelog, teamgamelog
from nba_api.stats.static import teams
import pandas as pd
import random

pd.set_option("display.max_columns", None)
pd.set_option("display.width", None)

CORE_COLUMNS = ["TEAM_ID", "TEAM_NAME", "TEAM_ABBREVIATION", "OFF_RATING", "DEF_RATING", "NET_RATING", "PACE"]

def get_team_stats():
    season = "2025-26"
    while True:
        try:
            input_season = input(f"Enter the season to analyze (default is {season}, format YYYY-YY): ").strip()
        except Exception as error:
            print(f"An error occurred while reading the season: {error}. Using default season: {season}")
            break

        if input_season == "":
            print(f"No season entered. Using default season: {season}")
            break

        season_parts = input_season.split("-")
        valid_format = (
            len(season_parts) == 2
            and len(season_parts[0]) == 4
            and len(season_parts[1]) == 2
            and season_parts[0].isdigit()
            and season_parts[1].isdigit()
        )
        valid_years = (
            valid_format
            and int(season_parts[1]) == (int(season_parts[0]) + 1) % 100
        )

        if valid_years:
            season = input_season
            break

        print("Invalid season. Please enter a season in YYYY-YY format, such as 2025-26.")

    stats = leaguedashteamstats.LeagueDashTeamStats(season=season, season_type_all_star="Regular Season", per_mode_detailed="Per100Possessions", measure_type_detailed_defense="Advanced")
    df = stats.get_data_frames()[0]
    team_abbreviations = {
        team["id"]: team["abbreviation"] for team in teams.get_teams()
    }
    df["TEAM_ABBREVIATION"] = df["TEAM_ID"].map(team_abbreviations)
    df_core = df[CORE_COLUMNS]
    return df_core, season

def get_team_by_name(df_core):
    normalized_names = (
        df_core["TEAM_NAME"]
        .str.split()
        .str.join(" ")
        .str.casefold()
    )

    normalized_abbreviations = (
        df_core["TEAM_ABBREVIATION"]
        .str.casefold()
    )

    while True:
        try:
            team_name = input("Enter the team's full name or abbreviation: ")
        except Exception as error:
            print(f"An error occurred while reading the team name: {error}")
            continue

        normalized_input = " ".join(team_name.split()).casefold()
        if not normalized_input:
            print("Please enter the team's full name or abbreviation.")
            continue

        matching_team = df_core[(normalized_names == normalized_input) | (normalized_abbreviations == normalized_input)]
        if matching_team.empty:
            print("Team not found. Please enter the full team name or abbreviation.")
            continue

        team_id = int(matching_team["TEAM_ID"].iloc[0])
        return team_id, matching_team

def get_season_game_logs(season):
    game_logs = leaguegamelog.LeagueGameLog(
        season=season,
        season_type_all_star="Regular Season",
        player_or_team_abbreviation="T",
    )
    return game_logs.get_data_frames()[0]

def get_team_game_logs(team_id, season):
    team_log = teamgamelog.TeamGameLog(
        team_id=team_id,
        season=season,
        season_type_all_star="Regular Season",
    )
    return team_log.get_data_frames()[0]

def get_team_margin_logs(team_df, season_game_logs):
    team_id = team_df["TEAM_ID"].iloc[0]
    return season_game_logs[season_game_logs["TEAM_ID"] == team_id]

def get_home_court_adjustment(home_team_df, away_team_df, season_game_logs):
    NBA_AVERAGE_HOME_ADVANTAGE = 2.5
    RAW_HOME_EDGE_WEIGHT = 0.3
    LEAGUE_HOME_WEIGHT = 0.7
    home_gamelog = get_team_margin_logs(home_team_df, season_game_logs)
    away_gamelog = get_team_margin_logs(away_team_df, season_game_logs)

    home_team_home = home_gamelog[home_gamelog["MATCHUP"].str.contains("vs.")]
    home_team_home_margin = home_team_home["PLUS_MINUS"].mean()

    away_team_away = away_gamelog[away_gamelog["MATCHUP"].str.contains("@")]
    away_team_away_margin = away_team_away["PLUS_MINUS"].mean()

    raw_home_advantage = home_team_home_margin - away_team_away_margin

    adjusted_home_edge = (
        LEAGUE_HOME_WEIGHT * NBA_AVERAGE_HOME_ADVANTAGE +
        RAW_HOME_EDGE_WEIGHT * raw_home_advantage
    )
    return adjusted_home_edge


def projected_result(team_id, opponent_id, team_df, opponent_df, season, season_game_logs):
    team_gamelog = get_team_game_logs(team_id, season)
    team_stdev = team_gamelog["PTS"].std()
    if pd.isna(team_stdev):
        team_stdev = 12
    opponent_gamelog = get_team_game_logs(opponent_id, season)
    opponent_stdev = opponent_gamelog["PTS"].std()
    if pd.isna(opponent_stdev):
        opponent_stdev = 12

    expected_pace = (team_df["PACE"].iloc[0] + opponent_df["PACE"].iloc[0]) / 2

    # Repetition: these two rating calculations are mirror images.
    # Later, a helper function could calculate an expected rating for either team.
    team_expected_rating = (
        team_df["OFF_RATING"].iloc[0] + opponent_df["DEF_RATING"].iloc[0]
    ) / 2

    opponent_expected_rating = (
        opponent_df["OFF_RATING"].iloc[0] + team_df["DEF_RATING"].iloc[0]
    ) / 2

    team_mean = team_expected_rating * expected_pace / 100
    opponent_mean = opponent_expected_rating * expected_pace / 100

    team_wins = 0
    simulations = 10000
    home_court_adjustment = get_home_court_adjustment(team_df, opponent_df, season_game_logs)
    team_mean += home_court_adjustment

    for _ in range(simulations):
        team_points = random.gauss(team_mean, team_stdev)
        opponent_points = random.gauss(opponent_mean, opponent_stdev)

        if team_points > opponent_points:
            team_wins += 1

    win_probability = team_wins / simulations * 100

    return win_probability



df_core, season = get_team_stats()
season_game_logs = get_season_game_logs(season)
home_team_id, home_team_df = get_team_by_name(df_core)
away_team_id, away_team_df = get_team_by_name(df_core)

win_prob = projected_result(home_team_id, away_team_id, home_team_df, away_team_df, season, season_game_logs)
print(f"Projected win probability for {home_team_df['TEAM_NAME'].iloc[0]} against {away_team_df['TEAM_NAME'].iloc[0]}: {win_prob:.2f}%")
