from nba_api.stats.endpoints import leaguedashteamstats, teamgamelog
import pandas as pd
import random


pd.set_option("display.max_columns", None)
pd.set_option("display.width", None)
CORE_COLUMNS = ["TEAM_ID", "TEAM_NAME", "OFF_RATING", "DEF_RATING", "NET_RATING", "PACE"]

def get_team_stats():
    season = "2025-26"
    try:
        input_season = input(f"Enter the season to analyze (default is {season}, format YYYY-YY): ")
        if input_season.strip() != "":
            season = input_season.strip()
        else:
            print(f"No season entered. Using default season: {season}")
    except Exception as e:
        print(f"An error occurred: {e}. Using default season: {season}")
    stats = leaguedashteamstats.LeagueDashTeamStats(season=season, season_type_all_star="Regular Season", per_mode_detailed="Per100Possessions", measure_type_detailed_defense="Advanced")
    return stats.get_data_frames()[0], season

def get_team_game_logs(team_df, season):
    team_gamelog = teamgamelog.TeamGameLog(team_id=team_df["TEAM_ID"].iloc[0], season=season, season_type_all_star="Regular Season")
    df_team_gamelog = team_gamelog.get_data_frames()[0]
    mean_points = df_team_gamelog["PTS"].mean()
    stdev_points = df_team_gamelog["PTS"].std()
    return mean_points, stdev_points

def projected_result(team, opponent, season):
    _, team_stdev = get_team_game_logs(team, season)
    _, opponent_stdev = get_team_game_logs(opponent, season)

    expected_pace = (team["PACE"].iloc[0] + opponent["PACE"].iloc[0]) / 2

    team_expected_rating = (
        team["OFF_RATING"].iloc[0] + opponent["DEF_RATING"].iloc[0]
    ) / 2

    opponent_expected_rating = (
        opponent["OFF_RATING"].iloc[0] + team["DEF_RATING"].iloc[0]
    ) / 2

    team_mean = team_expected_rating * expected_pace / 100
    opponent_mean = opponent_expected_rating * expected_pace / 100

    team_wins = 0
    simulations = 10000

    for _ in range(simulations):
        team_points = random.gauss(team_mean, team_stdev)
        opponent_points = random.gauss(opponent_mean, opponent_stdev)

        if team_points > opponent_points:
            team_wins += 1

    win_probability = team_wins / simulations * 100

    return win_probability



df, season = get_team_stats()
df_core = df[CORE_COLUMNS]

thunder = df_core[df_core["TEAM_NAME"] == "Oklahoma City Thunder"]
spurs = df_core[df_core["TEAM_NAME"] == "San Antonio Spurs"]

win_prob = projected_result(thunder, spurs, season)
print(f"Projected win probability for {thunder['TEAM_NAME'].iloc[0]} against {spurs['TEAM_NAME'].iloc[0]}: {win_prob:.2f}%")
