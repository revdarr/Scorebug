# CFB ScoreBug

A Windows desktop application that displays live college football scores in a small, always-on-top window.

## Features

- **Always on Top**: Small window that stays visible while you work
- **Live Scores**: Shows top 25 CFB games with real-time updates
- **Detailed Info**: Displays team names, scores, game status, time remaining, and down & distance
- **Auto Refresh**: Updates scores every 45 seconds automatically
- **Manual Refresh**: Click to refresh immediately
- **Ranked Teams**: Shows team rankings when available
- **Dark Theme**: Easy on the eyes with a professional dark interface

## Installation

### Option 1: Run from Source
1. Make sure Python 3.7+ is installed
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Run the application:
   ```
   python main.py
   ```

### Option 2: Standalone Executable
1. Install PyInstaller:
   ```
   pip install -r requirements.txt
   ```
2. Build the executable:
   ```
   pyinstaller --onefile --windowed --name "CFB_ScoreBug" main.py
   ```
3. Find the executable in the `dist` folder

## Usage

- **Window Controls**: 
  - Resize the window as needed (minimum 500x600)
  - Use "Toggle On Top" to enable/disable always-on-top behavior
  - Close with the X button or Alt+F4

- **Score Display**:
  - Games are sorted by ESPN's ordering (typically by importance/ranking)
  - Ranked teams show their ranking number in parentheses
  - Live games show current time and quarter/period
  - Down and distance information appears in orange when available

- **Updates**:
  - Automatic refresh every 45 seconds
  - Manual refresh with the "Refresh Now" button
  - Last update time is displayed at the top

## Data Source

This application uses ESPN's public API to fetch college football scores and game information. No API key is required.

## System Requirements

- Windows 7 or later
- Internet connection for live scores
- Python 3.7+ (if running from source)

## Troubleshooting

- If scores don't load, check your internet connection
- If the window disappears, it may have minimized - check the taskbar
- For build issues, ensure all dependencies are installed correctly