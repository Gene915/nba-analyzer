def get_stats(stat_list):
    while True:
        try:
            stats = [int(x.strip()) for x in input(f"Give the {stat_list} in the last 5 games, seperated by commas: ").split(',')]
            if len(stats) != 5:
                print("Please enter exactly 5 integers separated by commas.")
                continue
            return stats
        except ValueError:
            print("Please enter valid integers separated by commas.")


def get_average(stat_list):
    average_stat = sum(stat_list)/len(stat_list)
    return average_stat

def get_std_dev(stat_list):
    mean = get_average(stat_list)
    variance = sum((x - mean) ** 2 for x in stat_list) / len(stat_list)
    return variance ** 0.5

def fast_get_stats():
    points = get_stats("points")
    assists = get_stats("assists")
    rebounds = get_stats("rebounds")
    minutes = get_stats("minutes played")
    return points, assists, rebounds, minutes

def fast_stats(points, assists, rebounds, minutes):
    average_points = get_average(points)
    average_assists = get_average(assists)
    average_rebounds = get_average(rebounds)
    average_minutes = get_average(minutes)
    std_dev_points = get_std_dev(points)
    std_dev_assists = get_std_dev(assists)
    std_dev_rebounds = get_std_dev(rebounds)
    std_dev_minutes = get_std_dev(minutes)

    if average_minutes > 0:
        points_per_minute = average_points / average_minutes
    else:
        points_per_minute = 0

    print(f"\nAverage minutes:               {average_minutes:8.2f}")
    print(f"Standard deviation of minutes: {std_dev_minutes:8.2f}\n")
    print(f"Average points:                {average_points:8.2f}")
    print(f"Standard deviation of points:  {std_dev_points:8.2f}")
    print(f"Points per minute:             {points_per_minute:8.2f}\n")
    print(f"Average assists:               {average_assists:8.2f}")
    print(f"Standard deviation of assists: {std_dev_assists:8.2f}\n")
    print(f"Average rebounds:              {average_rebounds:8.2f}")
    print(f"Standard deviation of rebounds:{std_dev_rebounds:8.2f}")
