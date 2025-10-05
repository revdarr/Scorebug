#!/usr/bin/env python3
"""
CFB Scorebug - A Windows desktop application for displaying live college football scores
"""

import tkinter as tk
from tkinter import ttk, messagebox
import requests
import json
from datetime import datetime
import threading
import time
import pytz

class CFBScoreBug:
    def __init__(self):
        self.root = tk.Tk()
        self.setup_window()
        self.setup_ui()
        self.games_data = []
        self.refresh_interval = 60  # seconds (increased to be API-friendly)
        self.is_running = True
        self.current_sport = "cfb"  # "cfb", "nfl", or "nba"
        self.compact_mode = False  # False = box layout, True = horizontal strip
        
    def setup_window(self):
        """Configure the main application window"""
        self.root.title("Sports ScoreBug")
        self.root.geometry("600x350")
        self.root.minsize(500, 300)
        self.root.resizable(True, True)
        
        # Always on top by default
        self.root.wm_attributes("-topmost", True)
        
        # Set icon and make it look professional
        self.root.configure(bg='#1e1e1e')
        
        # Handle window close event
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
    def setup_ui(self):
        """Create the user interface"""
        # Main frame
        main_frame = tk.Frame(self.root, bg='#1e1e1e')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Title
        self.title_label = tk.Label(
            main_frame, 
            text="College Football Live Games", 
            font=("Arial", 16, "bold"),
            fg='white',
            bg='#1e1e1e'
        )
        self.title_label.pack(pady=(0, 10))
        
        # Last updated label
        self.last_updated_label = tk.Label(
            main_frame,
            text="Loading...",
            font=("Arial", 10),
            fg='#cccccc',
            bg='#1e1e1e'
        )
        self.last_updated_label.pack()
        
        # Scrollable frame for games
        canvas = tk.Canvas(main_frame, bg='#1e1e1e', highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        self.scrollable_frame = tk.Frame(canvas, bg='#1e1e1e')
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Sport selection buttons
        sport_frame = tk.Frame(main_frame, bg='#1e1e1e')
        sport_frame.pack(fill=tk.X, pady=(5, 10))
        
        self.cfb_btn = tk.Button(
            sport_frame,
            text="College Football",
            command=lambda: self.switch_sport("cfb"),
            bg='#0078d4',
            fg='white',
            font=("Arial", 10, "bold")
        )
        self.cfb_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        self.nfl_btn = tk.Button(
            sport_frame,
            text="NFL",
            command=lambda: self.switch_sport("nfl"),
            bg='#666666',
            fg='white',
            font=("Arial", 10)
        )
        self.nfl_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        self.nba_btn = tk.Button(
            sport_frame,
            text="NBA",
            command=lambda: self.switch_sport("nba"),
            bg='#666666',
            fg='white',
            font=("Arial", 10)
        )
        self.nba_btn.pack(side=tk.LEFT)
        
        # Control buttons
        button_frame = tk.Frame(main_frame, bg='#1e1e1e')
        button_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=(10, 0))
        
        refresh_btn = tk.Button(
            button_frame,
            text="Refresh Now",
            command=self.manual_refresh,
            bg='#0078d4',
            fg='white',
            font=("Arial", 10)
        )
        refresh_btn.pack(side=tk.LEFT)
        
        self.layout_btn = tk.Button(
            button_frame,
            text="Horizontal",
            command=self.toggle_layout,
            bg='#666666',
            fg='white',
            font=("Arial", 10)
        )
        self.layout_btn.pack(side=tk.RIGHT, padx=(0, 5))
        
        self.toggle_btn = tk.Button(
            button_frame,
            text="On Top: ON",
            command=self.toggle_always_on_top,
            bg='#0078d4',
            fg='white',
            font=("Arial", 10)
        )
        self.toggle_btn.pack(side=tk.RIGHT)
        
    def fetch_scores(self):
        """Fetch football scores from ESPN API (CFB or NFL)
        
        ESPN's API is generally rate-limited but generous for personal use.
        We refresh every 60 seconds to be respectful.
        """
        try:
            # ESPN API endpoints
            if self.current_sport == "cfb":
                url = "https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard"
            elif self.current_sport == "nfl":
                url = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard"
            else:  # NBA
                url = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard"
            
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            games = []
            
            # Parse the API response - only show truly live games
            if 'events' in data:
                for event in data['events']:
                    # Get status information
                    status_info = event['competitions'][0]['status']['type']
                    status_type = status_info['name']
                    status_state = status_info.get('state', '')
                    status_detail = status_info.get('detail', '')
                    
                    # Show live games and today's scheduled games for NBA (since season might not be active)
                    if (status_type == 'STATUS_IN_PROGRESS' or 
                        status_state == 'in' or
                        'halftime' in status_detail.lower() or
                        'intermission' in status_detail.lower() or
                        (self.current_sport == 'nba' and status_type == 'STATUS_SCHEDULED')):
                        game_info = self.parse_game_data(event)
                        if game_info:
                            games.append(game_info)
            
            return games
            
        except requests.RequestException as e:
            print(f"Network error fetching {self.current_sport.upper()} scores: {e}")
            return []
        except Exception as e:
            print(f"Error parsing {self.current_sport.upper()} scores: {e}")
            return []
    
    def parse_game_data(self, event):
        """Parse individual game data from ESPN API response"""
        try:
            game = {}
            
            # Basic game info
            competition = event['competitions'][0]
            game['id'] = event['id']
            game['status'] = competition['status']['type']['detail']
            game['clock'] = competition['status'].get('displayClock', '')
            game['period'] = competition['status'].get('period', 0)
            
            # Teams
            competitors = competition['competitors']
            home_team = next(team for team in competitors if team['homeAway'] == 'home')
            away_team = next(team for team in competitors if team['homeAway'] == 'away')
            
            game['home_team'] = {
                'name': home_team['team']['displayName'],
                'abbreviation': home_team['team']['abbreviation'],
                'score': home_team.get('score', '0'),
                'rank': home_team.get('curatedRank', {}).get('current'),
                'id': home_team['team']['id']
            }
            
            game['away_team'] = {
                'name': away_team['team']['displayName'],
                'abbreviation': away_team['team']['abbreviation'],
                'score': away_team.get('score', '0'),
                'rank': away_team.get('curatedRank', {}).get('current'),
                'id': away_team['team']['id']
            }
            
            # Situation (down and distance)
            situation = competition.get('situation', {})
            if situation:
                game['down'] = situation.get('shortDownDistanceText', '')
                game['possession'] = situation.get('possession')
            else:
                game['down'] = ''
                game['possession'] = None
                
            return game
            
        except Exception as e:
            print(f"Error parsing individual game: {e}")
            return None
    
    def update_display(self):
        """Update the display with current game data"""
        # Clear existing widgets
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        if not self.games_data:
            sport_names = {"cfb": "College Football", "nfl": "NFL", "nba": "NBA"}
            sport_name = sport_names.get(self.current_sport, "Games")
            no_games_label = tk.Label(
                self.scrollable_frame,
                text=f"No {sport_name} games available\\nTry switching sports or check back later",
                font=("Arial", 12),
                fg='#cccccc',
                bg='#1e1e1e',
                justify=tk.CENTER
            )
            no_games_label.pack(pady=20)
            return
        
        # Create game widgets
        for i, game in enumerate(self.games_data):
            self.create_game_widget(game, i)
    
    def create_game_widget(self, game, index):
        """Create a widget for displaying a single game"""
        if self.compact_mode:
            self.create_horizontal_game_widget(game, index)
        else:
            self.create_box_game_widget(game, index)
    
    def create_box_game_widget(self, game, index):
        """Create a compact box layout for a game"""
        # Game frame - compact box
        game_frame = tk.Frame(
            self.scrollable_frame,
            bg='#2d2d2d',
            relief=tk.RAISED,
            borderwidth=1
        )
        game_frame.pack(fill=tk.X, pady=1, padx=2)
        
        # Teams and scores (compact box)
        teams_frame = tk.Frame(game_frame, bg='#2d2d2d')
        teams_frame.pack(fill=tk.X, padx=3, pady=1)
        
        # Away team with possession indicator (compact)
        away_rank = f"({game['away_team']['rank']}) " if game['away_team']['rank'] and game['away_team']['rank'] <= 25 else ""
        # Only show possession for football, not basketball
        away_possession = " ●" if self.current_sport in ['cfb', 'nfl'] and game.get('possession') == game['away_team'].get('id') else ""
        away_text = f"{away_rank}{game['away_team']['abbreviation']}{away_possession}"
        away_label = tk.Label(
            teams_frame,
            text=away_text,
            font=("Arial", 8, "bold"),
            fg='#00ff00' if away_possession else 'white',
            bg='#2d2d2d',
            width=10,
            anchor='w'
        )
        away_label.pack(side=tk.LEFT)
        
        away_score = tk.Label(
            teams_frame,
            text=game['away_team']['score'],
            font=("Arial", 9, "bold"),
            fg='white',
            bg='#2d2d2d',
            width=3
        )
        away_score.pack(side=tk.LEFT, padx=(2, 5))
        
        # VS or dash
        vs_label = tk.Label(
            teams_frame,
            text="@",
            font=("Arial", 10),
            fg='#cccccc',
            bg='#2d2d2d'
        )
        vs_label.pack(side=tk.LEFT, padx=5)
        
        # Home team with possession indicator (compact)
        home_rank = f"({game['home_team']['rank']}) " if game['home_team']['rank'] and game['home_team']['rank'] <= 25 else ""
        # Only show possession for football, not basketball  
        home_possession = " ●" if self.current_sport in ['cfb', 'nfl'] and game.get('possession') == game['home_team'].get('id') else ""
        home_text = f"{home_rank}{game['home_team']['abbreviation']}{home_possession}"
        home_label = tk.Label(
            teams_frame,
            text=home_text,
            font=("Arial", 8, "bold"),
            fg='#00ff00' if home_possession else 'white',
            bg='#2d2d2d',
            width=10,
            anchor='w'
        )
        home_label.pack(side=tk.LEFT, padx=(5, 2))
        
        home_score = tk.Label(
            teams_frame,
            text=game['home_team']['score'],
            font=("Arial", 9, "bold"),
            fg='white',
            bg='#2d2d2d',
            width=3
        )
        home_score.pack(side=tk.LEFT, padx=(2, 5))
        
        # Game status and situation (compact box)
        status_frame = tk.Frame(game_frame, bg='#2d2d2d')
        status_frame.pack(fill=tk.X, padx=3, pady=(0, 1))
        
        # Status (time/period)
        status_text = game['status']
        if game['clock'] and game['period']:
            status_text = f"{game['clock']} - {self.get_period_text(game['period'])}"
        
        status_label = tk.Label(
            status_frame,
            text=status_text,
            font=("Arial", 7),
            fg='#cccccc',
            bg='#2d2d2d'
        )
        status_label.pack(side=tk.LEFT)
        
        # Down and distance (only for football)
        if game['down'] and self.current_sport in ['cfb', 'nfl']:
            situation_label = tk.Label(
                status_frame,
                text=game['down'],
                font=("Arial", 7),
                fg='#ffaa00',
                bg='#2d2d2d'
            )
            situation_label.pack(side=tk.RIGHT)
    
    def create_horizontal_game_widget(self, game, index):
        """Create ultra-compact horizontal layout for a game"""
        # Single horizontal frame for each game
        game_frame = tk.Frame(
            self.scrollable_frame,
            bg='#2d2d2d',
            relief=tk.FLAT,
            borderwidth=0
        )
        game_frame.pack(side=tk.LEFT, padx=2, pady=1)
        
        # Away team with possession
        away_rank = f"({game['away_team']['rank']})" if game['away_team']['rank'] and game['away_team']['rank'] <= 25 else ""
        away_possession = "●" if self.current_sport in ['cfb', 'nfl'] and game.get('possession') == game['away_team'].get('id') else ""
        away_text = f"{away_rank}{game['away_team']['abbreviation']}{away_possession}"
        
        away_label = tk.Label(
            game_frame,
            text=f"{away_text} {game['away_team']['score']}",
            font=("Arial", 8, "bold"),
            fg='#00ff00' if away_possession else 'white',
            bg='#2d2d2d'
        )
        away_label.pack(side=tk.TOP)
        
        # VS
        vs_label = tk.Label(
            game_frame,
            text="@",
            font=("Arial", 7),
            fg='#888',
            bg='#2d2d2d'
        )
        vs_label.pack(side=tk.TOP)
        
        # Home team with possession
        home_rank = f"({game['home_team']['rank']})" if game['home_team']['rank'] and game['home_team']['rank'] <= 25 else ""
        home_possession = "●" if self.current_sport in ['cfb', 'nfl'] and game.get('possession') == game['home_team'].get('id') else ""
        home_text = f"{home_rank}{game['home_team']['abbreviation']}{home_possession}"
        
        home_label = tk.Label(
            game_frame,
            text=f"{home_text} {game['home_team']['score']}",
            font=("Arial", 8, "bold"),
            fg='#00ff00' if home_possession else 'white',
            bg='#2d2d2d'
        )
        home_label.pack(side=tk.TOP)
        
        # Status and down info (if space allows)
        status_text = ""
        if game['clock'] and game['period']:
            status_text = f"{game['clock']}-{self.get_period_text(game['period'])}"
        elif game['status']:
            status_text = game['status'][:10]  # Truncate long status
            
        if game['down'] and self.current_sport in ['cfb', 'nfl']:
            status_text += f" {game['down']}"
            
        if status_text:
            status_label = tk.Label(
                game_frame,
                text=status_text,
                font=("Arial", 6),
                fg='#cccccc',
                bg='#2d2d2d'
            )
            status_label.pack(side=tk.TOP)
    
    def get_period_text(self, period):
        """Convert period number to readable text"""
        if self.current_sport == "nba":
            period_map = {
                1: "1st", 2: "2nd", 3: "3rd", 4: "4th", 5: "OT"
            }
            return period_map.get(period, f"{period}OT" if period > 4 else "")
        else:  # Football
            period_map = {
                1: "1st", 2: "2nd", 3: "3rd", 4: "4th", 5: "OT"
            }
            return period_map.get(period, f"{period}OT" if period > 4 else "")
    
    def refresh_scores(self):
        """Refresh scores in a separate thread"""
        def refresh_worker():
            while self.is_running:
                try:
                    new_games = self.fetch_scores()
                    if new_games:
                        self.games_data = new_games
                        
                        # Update UI in main thread
                        self.root.after(0, self.update_display)
                        # Convert to EST and 12-hour format
                        est = pytz.timezone('US/Eastern')
                        now_est = datetime.now(est)
                        time_str = now_est.strftime('%I:%M:%S %p EST').lstrip('0')
                        self.root.after(0, lambda: self.last_updated_label.configure(
                            text=f"Last updated: {time_str}"
                        ))
                    
                    # Wait before next refresh
                    for _ in range(self.refresh_interval):
                        if not self.is_running:
                            break
                        time.sleep(1)
                        
                except Exception as e:
                    print(f"Error in refresh worker: {e}")
                    time.sleep(10)  # Wait before retrying
        
        # Start refresh thread
        refresh_thread = threading.Thread(target=refresh_worker, daemon=True)
        refresh_thread.start()
    
    def manual_refresh(self):
        """Manually trigger a refresh"""
        def manual_refresh_worker():
            try:
                self.last_updated_label.configure(text="Refreshing...")
                new_games = self.fetch_scores()
                if new_games:
                    self.games_data = new_games
                    self.root.after(0, self.update_display)
                    # Convert to EST and 12-hour format
                    est = pytz.timezone('US/Eastern')
                    now_est = datetime.now(est)
                    time_str = now_est.strftime('%I:%M:%S %p EST').lstrip('0')
                    self.root.after(0, lambda: self.last_updated_label.configure(
                        text=f"Last updated: {time_str}"
                    ))
                else:
                    sport_names = {"cfb": "CFB", "nfl": "NFL", "nba": "NBA"}
                    sport_name = sport_names.get(self.current_sport, "Games")
                    self.root.after(0, lambda: self.last_updated_label.configure(
                        text=f"No {sport_name} games available"
                    ))
            except Exception as e:
                print(f"Manual refresh error: {e}")
                self.root.after(0, lambda: self.last_updated_label.configure(
                    text=f"Network error - check connection"
                ))
        
        threading.Thread(target=manual_refresh_worker, daemon=True).start()
    
    def switch_sport(self, sport):
        """Switch between CFB, NFL, and NBA"""
        self.current_sport = sport
        
        # Update button styles
        self.cfb_btn.configure(bg='#666666', font=("Arial", 10))
        self.nfl_btn.configure(bg='#666666', font=("Arial", 10))
        self.nba_btn.configure(bg='#666666', font=("Arial", 10))
        
        if sport == "cfb":
            self.cfb_btn.configure(bg='#0078d4', font=("Arial", 10, "bold"))
            self.title_label.configure(text="College Football Live Games")
        elif sport == "nfl":
            self.nfl_btn.configure(bg='#0078d4', font=("Arial", 10, "bold"))
            self.title_label.configure(text="NFL Live Games")
        else:  # NBA
            self.nba_btn.configure(bg='#0078d4', font=("Arial", 10, "bold"))
            self.title_label.configure(text="NBA Live Games")
        
        # Refresh with new sport
        self.manual_refresh()
    
    def toggle_layout(self):
        """Toggle between box and horizontal layouts"""
        self.compact_mode = not self.compact_mode
        
        if self.compact_mode:
            # Switch to horizontal strip mode
            self.layout_btn.configure(text="Box View")
            self.root.geometry("1200x120")
            self.root.minsize(800, 100)
        else:
            # Switch to box mode  
            self.layout_btn.configure(text="Horizontal")
            self.root.geometry("600x350")
            self.root.minsize(500, 300)
            
        # Refresh display with new layout
        self.update_display()
    
    def toggle_always_on_top(self):
        """Toggle the always on top feature"""
        current = self.root.wm_attributes("-topmost")
        new_state = not current
        self.root.wm_attributes("-topmost", new_state)
        
        # Update button text to show current state
        if new_state:
            self.toggle_btn.configure(text="On Top: ON", bg='#0078d4')
        else:
            self.toggle_btn.configure(text="On Top: OFF", bg='#666666')
    
    def on_closing(self):
        """Handle application close"""
        self.is_running = False
        self.root.quit()
        self.root.destroy()
    
    def run(self):
        """Start the application"""
        # Start the refresh thread
        self.refresh_scores()
        
        # Initial load
        self.manual_refresh()
        
        # Start the GUI
        self.root.mainloop()

if __name__ == "__main__":
    try:
        app = CFBScoreBug()
        app.run()
    except Exception as e:
        print(f"Application error: {e}")
        messagebox.showerror("Error", f"An error occurred: {e}")