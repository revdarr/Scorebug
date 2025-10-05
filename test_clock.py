import requests

# Test NFL API for clock data
response = requests.get('https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard')
data = response.json()

print('NFL Games Clock Check:')
print('=' * 50)

for i, event in enumerate(data['events'][:3]):
    if event['competitions'][0]['status']['type']['name'] == 'STATUS_IN_PROGRESS':
        competition = event['competitions'][0]
        teams = competition['competitors']
        
        away_team = next(t for t in teams if t['homeAway'] == 'away')
        home_team = next(t for t in teams if t['homeAway'] == 'home')
        
        status = competition['status']
        
        print(f'{i+1}. {away_team["team"]["abbreviation"]} @ {home_team["team"]["abbreviation"]}')
        print(f'   Status type: {status["type"]["name"]}')
        print(f'   Status detail: {status["type"]["detail"]}')
        print(f'   Display clock: "{status.get("displayClock", "NONE")}"')
        print(f'   Clock: "{status.get("clock", "NONE")}"')
        print(f'   Period: {status.get("period", "NONE")}')
        print(f'   Raw status object keys: {list(status.keys())}')
        print()