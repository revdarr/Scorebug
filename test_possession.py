import requests

# Test NFL API for possession data
response = requests.get('https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard')
data = response.json()

print('NFL Games Possession Check:')
print('=' * 50)

for i, event in enumerate(data['events'][:5]):
    if event['competitions'][0]['status']['type']['name'] == 'STATUS_IN_PROGRESS':
        competition = event['competitions'][0]
        teams = competition['competitors']
        
        away_team = next(t for t in teams if t['homeAway'] == 'away')
        home_team = next(t for t in teams if t['homeAway'] == 'home')
        
        # Get situation data
        situation = competition.get('situation', {})
        possession_team_id = situation.get('possession')
        down_distance = situation.get('shortDownDistanceText', 'No down info')
        
        print(f'{i+1}. {away_team["team"]["abbreviation"]} @ {home_team["team"]["abbreviation"]}')
        print(f'   Away Team ID: {away_team["team"]["id"]}, Score: {away_team.get("score", "0")}')
        print(f'   Home Team ID: {home_team["team"]["id"]}, Score: {home_team.get("score", "0")}')
        print(f'   Possession: {possession_team_id}')
        print(f'   Down & Distance: {down_distance}')
        
        # Show who has possession
        if possession_team_id == away_team["team"]["id"]:
            print(f'   → {away_team["team"]["abbreviation"]} has the ball ●')
        elif possession_team_id == home_team["team"]["id"]:
            print(f'   → {home_team["team"]["abbreviation"]} has the ball ●')
        else:
            print('   → No possession data available')
        print()