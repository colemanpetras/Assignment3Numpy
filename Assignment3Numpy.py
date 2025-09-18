import numpy as np
import csv
import os

def analyze_player_stats_numpy(filepath):

    try:
        # Define the header to map column names to the correct data types.
        data_header = [
            'League', 'Season', 'Stage', 'Player', 'Team', 'GP', 'MIN', 'FGM', 'FGA',
            '3PM', '3PA', 'FTM', 'FTA', 'TOV', 'PF', 'ORB', 'DRB', 'REB', 'AST',
            'STL', 'BLK', 'PTS', 'birth_year', 'birth_month', 'birth_date', 'height',
            'height_cm', 'weight', 'weight_kg', 'nationality', 'high_school',
            'draft_round', 'draft_pick', 'draft_team'
        ]
        
        # Identify the columns that should contain numeric data
        numeric_cols = [
            'GP', 'MIN', 'FGM', 'FGA', '3PM', '3PA', 'FTM', 'FTA', 'TOV', 'PF',
            'ORB', 'DRB', 'REB', 'AST', 'STL', 'BLK', 'PTS', 'height_cm', 'weight', 'weight_kg'
        ]

        # Use the csv module to read the data
        with open(filepath, 'r', newline='') as file:
            reader = csv.reader(file)
            header_row = next(reader)  # Skip the header row
            raw_data = list(reader)

        # Create a dictionary to hold the columns with their correct types
        data_dict = {field: [] for field in data_header}

        # Manually parse and fill the dictionary, converting types as needed
        for row in raw_data:
            for i, field_name in enumerate(data_header):
                value = row[i] if i < len(row) else ''
                
                if field_name in numeric_cols:
                    try:
                        data_dict[field_name].append(float(value))
                    except (ValueError, IndexError):
                        # Append 0.0 for missing or non-numeric values
                        data_dict[field_name].append(0.0)
                else:
                    data_dict[field_name].append(value)

        # Create a structured NumPy array from the data
        dtype = [(field, 'f8' if field in numeric_cols else 'U50') for field in data_header]
        data = np.zeros(len(raw_data), dtype=dtype)
        for field in data_header:
            data[field] = data_dict[field]

        # Access relevant columns by their names
        gp = data['GP']
        min_played = data['MIN']
        fgm = data['FGM']
        fga = data['FGA']
        tpm = data['3PM']
        tpa = data['3PA']
        ftm = data['FTM']
        fta = data['FTA']
        stl = data['STL']
        blk = data['BLK']
        pts = data['PTS']

        # Perform the calculations using numpy.where to prevent division by zero.

        # 1. Field Goal Accuracy
        field_goal_accuracy = np.where(fga > 0, fgm / fga, 0)

        # 2. Three Point Accuracy
        three_point_accuracy = np.where(tpa > 0, tpm / tpa, 0)

        # 3. Free Throw Accuracy
        free_throw_accuracy = np.where(fta > 0, ftm / fta, 0)

        # 4. Average Points Per Minute
        avg_pts_per_min = np.where(min_played > 0, pts / min_played, 0)

        # 5. Overall Shooting Accuracy
        overall_shooting_accuracy = np.where((fga + tpa) > 0, (fgm + tpm) / (fga + tpa), 0)

        # 6. Average Blocks per Game
        avg_blocks_per_game = np.where(gp > 0, blk / gp, 0)

        # 7. Average Steals per Game
        avg_steals_per_game = np.where(gp > 0, stl / gp, 0)

        # Combine the original data with the calculated stats
        results_dtype = [
            ('Season', data.dtype['Season']),
            ('Player', data.dtype['Player']),
            ('Field_Goal_Accuracy', 'f8'),
            ('Three_Point_Accuracy', 'f8'),
            ('Free_Throw_Accuracy', 'f8'),
            ('Avg_Points_Per_Minute', 'f8'),
            ('Overall_Shooting_Accuracy', 'f8'),
            ('Avg_Blocks_Per_Game', 'f8'),
            ('Avg_Steals_Per_Game', 'f8')
        ]
        
        structured_results = np.empty(len(raw_data), dtype=results_dtype)
        structured_results['Season'] = data['Season']
        structured_results['Player'] = data['Player']
        structured_results['Field_Goal_Accuracy'] = field_goal_accuracy
        structured_results['Three_Point_Accuracy'] = three_point_accuracy
        structured_results['Free_Throw_Accuracy'] = free_throw_accuracy
        structured_results['Avg_Points_Per_Minute'] = avg_pts_per_min
        structured_results['Overall_Shooting_Accuracy'] = overall_shooting_accuracy
        structured_results['Avg_Blocks_Per_Game'] = avg_blocks_per_game
        structured_results['Avg_Steals_Per_Game'] = avg_steals_per_game
        
        return structured_results

    except FileNotFoundError:
        print(f"Error: The file '{filepath}' was not found.")
        return None

if __name__ == '__main__':
    # Determine the directory of the script and construct the file path
    script_dir = os.path.dirname(os.path.abspath(__file__))
    file_name = 'players_stats_by_season_full_details.csv'
    file_path = os.path.join(script_dir, file_name)
    
    # Run the analysis
    analysis_results = analyze_player_stats_numpy(file_path)

    # Print the results of the analysis
    if analysis_results is not None:
        
        metrics_to_sort = [
            'Field_Goal_Accuracy',
            'Three_Point_Accuracy',
            'Free_Throw_Accuracy',
            'Avg_Points_Per_Minute',
            'Overall_Shooting_Accuracy',
            'Avg_Blocks_Per_Game',
            'Avg_Steals_Per_Game'
        ]

        for metric in metrics_to_sort:
            print(f"\n--- Top 100 Players by {metric.replace('_', ' ')} ---")
            
            # Sort the array in descending order
            sorted_results = np.sort(analysis_results, order=metric)[::-1]
            
            # Select the top 100
            top_100 = sorted_results[:100]

            # Print the formatted header
            header_format = "{:<5} | {:<20} | {:<25} | {:<25}"
            row_format = "{:<5} | {:<20} | {:<25} | {:<25.3f}"
            
            print(header_format.format("Rank", "Season", "Player", metric.replace('_', ' ')))
            print("-" * 80)
            
            # Print the top 100 results
            for rank, row in enumerate(top_100):
                print(row_format.format(
                    rank + 1,
                    row['Season'],
                    row['Player'],
                    row[metric]
                ))

