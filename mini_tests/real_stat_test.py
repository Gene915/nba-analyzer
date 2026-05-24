import pandas as pd # type: ignore
from nba_api.stats.static import players # type: ignore
from nba_api.stats.endpoints import playergamelog # type: ignore
from average_test import fast_stats

def get_player_id():
    while True:
        try:
            input_player_name = input("Enter the player's full complete name: ")
            player_name = input_player_name.strip()
            player = players.find_players_by_full_name(player_name)
            if not player or len(player) == 0:
                print("Player not found. Please check the name and try again.")
                continue
            else:
                break
        except Exception as e:
            print(f"An error occurred: {e}")
            continue

    if len(player) > 1:
        print("Multiple players found with that name. Please be more specific.")
        for idx, p in enumerate(player):
            print(f"{idx + 1}: {p['full_name']} (ID: {p['id']})")
        while True:
            try:
                selection = int(input("Select the player by entering the corresponding number: "))
                if 1 <= selection <= len(player):
                    player_id = player[selection - 1]['id']
                    print()
                    print(player[selection - 1])
                    break
                else:
                    print("Invalid selection. Please enter a number from the list.")
            except ValueError:
                print("Please enter a valid number.")
    else:
        player_id = player[0]['id']
    return player_id

def get_game_logs(player_id):
    regular_log = playergamelog.PlayerGameLog(player_id=player_id, season_type_all_star='Regular Season')
    df_regular_log = regular_log.get_data_frames()[0]
    df_regular_log["SEASON_TYPE"] = "Regular Season"

    playoff_log = playergamelog.PlayerGameLog(player_id=player_id, season_type_all_star='Playoffs')
    df_playoff_log = playoff_log.get_data_frames()[0]
    df_playoff_log["SEASON_TYPE"] = "Playoffs"

    df_gamelog = pd.concat([df_regular_log, df_playoff_log], ignore_index=True)
    df_gamelog["GAME_DATE_SORT"] = pd.to_datetime(df_gamelog["GAME_DATE"])
    df_gamelog = df_gamelog.sort_values("GAME_DATE_SORT", ascending=False).reset_index(drop=True)

    return df_gamelog

def get_n_games_stats(player_id):
    n = 5
    try:
        input_n = input(f"Enter the number of recent games to analyze (default is {n}, 0 < n <= 100): ")
        if input_n.strip() != "":
            n = int(input_n)
            if 0 < n <= 100:  # Assuming a reasonable limit of 100 games
                print(f"Analyzing the last {n} games.")
            else:
                print("Please enter a positive integer within reasonable limits. Using default value of 5.")
                n = 5
        else:
            print(f"No input provided. Using default value of {n}.")
    except ValueError:
        print("Invalid input. Using default value.")

    df_gamelog = get_game_logs(player_id)
    last_n_games = df_gamelog.head(n)

    points = last_n_games['PTS'].tolist()
    assists = last_n_games['AST'].tolist()
    rebounds = last_n_games['REB'].tolist()
    minutes = last_n_games['MIN'].tolist()


    print(f"\nLast {n} Games:\n")

    print(
        last_n_games[
            ["GAME_DATE", "SEASON_TYPE", "MATCHUP", "MIN", "PTS", "REB", "AST"]
        ]
    )

    print(f"\nCalculating averages and standard deviations for last {n} games...")
    fast_stats(points, assists, rebounds, minutes)

def hit_chance_calculator(player_id):
    n = 10
    try:
        input_n = input(f"\nHit chance calculator: Enter the number of recent games to analyze (default is {n}, 0 < n <= 100): ")
        if input_n.strip() != "":
            n = int(input_n)
            if 0 < n <= 100:  # Assuming a reasonable limit of 100 games
                print(f"Analyzing the last {n} games.")
            else:
                print("Please enter a positive integer within reasonable limits. Using default value of 10.")
                n = 10
        else:
            print(f"No input provided. Using default value of {n}.")
    except ValueError:
        print("Invalid input. Using default value.")
    
    try:
        stat = input("Enter the stat to analyze (e.g., PTS, REB, AST): ").strip().upper()
        if stat not in ['PTS', 'REB', 'AST']:
            while stat not in ['PTS', 'REB', 'AST']:
                stat = input("Invalid stat. Please enter 'PTS', 'REB', or 'AST'.").strip().upper()
    except ValueError:
        print("Invalid input. Using default value of points.")
        stat = 'PTS'
    
    try:
        direction = input("Do you want to calculate the chance of going over or under the line? (Enter 'over' or 'under'): ").strip().lower()
        if direction not in ['over', 'under']:
            while direction not in ['over', 'under']:
                direction = input("Invalid direction. Please enter 'over' or 'under': ").strip().lower()
        line = float(input("Enter the line for the stat (e.g., 20.5 for points): ").strip())
        if line < 0:
            while line < 0:
                line = float(input("Line cannot be negative. Try again."))
    except ValueError:
        print("Invalid input. Using default value of 20.5.")
        line = 20.5

    df_gamelog = get_game_logs(player_id)
    last_n_games = df_gamelog.head(n)

    hits = 0
    for value in last_n_games[stat]:
        if direction == 'under':
            if value < line:
                hits += 1
        else:  # direction == 'over'
            if value > line:
                hits += 1
    
    hit_rate = (hits/len(last_n_games)) * 100
    print(f"\n{stat} {direction} {line} hit in {hits}/{len(last_n_games)} games: hit rate of {hit_rate:.2f}%")

player_id = get_player_id()
while True:
    print(f"\nMenu:\n1. Get stats for last n games\n2. Hit Rate Calculator\n3. Change player\n4. Exit")
    choice = input("Enter your choice (1, 2, 3, or 4): ")
    if choice == '1':
        get_n_games_stats(player_id)
    elif choice == '2':
        hit_chance_calculator(player_id)
    elif choice == '3':
        player_id = get_player_id()
    elif choice == '4':
        print("\nExiting the program. Goodbye!")
        break
    else:
        print("Invalid choice. Please enter 1, 2, 3, or 4.")