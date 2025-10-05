import requests

# Test NFL API
response = requests.get('https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard')
data = response.json()

print('NFL Games Status Check:')
print('=' * 40)

for i, event in enumerate(data['events'][:8]):
    status = event['competitions'][0]['status']['type']
    teams = event['competitions'][0]['competitors']
    
    away_team = next(t for t in teams if t['homeAway'] == 'away')['team']['abbreviation']
    home_team = next(t for t in teams if t['homeAway'] == 'home')['team']['abbreviation']
    
    print(f'{i+1}. {away_team} @ {home_team}')
    print(f'   Name: "{status["name"]}"')
    print(f'   State: "{status.get("state", "N/A")}"')
    print(f'   Detail: "{status.get("detail", "N/A")}"')
    print()