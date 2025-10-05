import requests

# Test NBA API
response = requests.get('https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard')
print(f'NBA API Status: {response.status_code}')

if response.status_code == 200:
    data = response.json()
    events = data.get('events', [])
    print(f'NBA Total games: {len(events)}')
    
    print('\nNBA Games Status Check:')
    print('=' * 40)
    
    for i, event in enumerate(events[:8]):
        status = event['competitions'][0]['status']['type']
        teams = event['competitions'][0]['competitors']
        
        away_team = next(t for t in teams if t['homeAway'] == 'away')['team']['abbreviation']
        home_team = next(t for t in teams if t['homeAway'] == 'home')['team']['abbreviation']
        
        print(f'{i+1}. {away_team} @ {home_team}')
        print(f'   Name: "{status["name"]}"')
        print(f'   State: "{status.get("state", "N/A")}"')
        print(f'   Detail: "{status.get("detail", "N/A")}"')
        
        # Check if it would be considered "live"
        status_type = status['name']
        status_state = status.get('state', '')
        status_detail = status.get('detail', '')
        
        is_live = (status_type == 'STATUS_IN_PROGRESS' or 
                  status_state == 'in' or
                  'halftime' in status_detail.lower() or
                  'intermission' in status_detail.lower())
        
        print(f'   Would be shown as live: {is_live}')
        print()
else:
    print(f'NBA API Error: {response.text}')