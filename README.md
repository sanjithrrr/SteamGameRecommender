# Steam Game Recommender

A web application that connects to your Steam account, analyzes your game library and playtime, and recommends new games based on your preferences using content-based filtering.

## Features
- Connect with your Steam account (Steam ID & API Key)
- Analyze your most-played games and favorite genres
- Get personalized game recommendations
- Visualize your gaming trends

## Tech Stack
- Frontend: Streamlit
- Backend: Python (pandas, scikit-learn)
- External APIs: Steam Web API, optional SteamSpy/static metadata

## Setup
1. Clone the repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the app:
   ```bash
   streamlit run app.py
   ```

## Usage
- Enter your Steam ID and API Key to get started.
- View your top games, favorite genres, and recommendations.

## Notes
- You can get your Steam API Key from https://steamcommunity.com/dev/apikey
- Your Steam ID can be found in your Steam profile URL. 