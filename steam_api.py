import requests
import pandas as pd

def fetch_owned_games(steam_id: str, api_key: str):
    """
    Fetch the list of owned games and playtime for a user from the Steam Web API.
    Returns a pandas DataFrame with columns: appid, name, playtime_forever, img_icon_url, etc.
    """
    url = (
        f"https://api.steampowered.com/IPlayerService/GetOwnedGames/v1/?key={api_key}"
        f"&steamid={steam_id}&include_appinfo=1&include_played_free_games=1"
    )
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        games = data.get("response", {}).get("games", [])
        if not games:
            return pd.DataFrame()
        df = pd.DataFrame(games)
        return df
    except Exception as e:
        print(f"Error fetching owned games: {e}")
        return pd.DataFrame()

def fetch_game_details(app_id: str):
    """Fetch detailed information about a specific game including tags/genres."""
    url = f"https://store.steampowered.com/api/appdetails?appids={app_id}"
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        if data.get(str(app_id), {}).get("success"):
            game_data = data[str(app_id)]["data"]
            return {
                "name": game_data.get("name", ""),
                "genres": [g["description"] for g in game_data.get("genres", [])],
                "tags": [t["name"] for t in game_data.get("categories", [])],
                "description": game_data.get("detailed_description", "")
            }
    except Exception as e:
        print(f"Error fetching game details for {app_id}: {e}")
    return None

# Simple tag mapping for common games (fallback)
COMMON_GAME_TAGS = {
    "Counter-Strike 2": ["FPS", "Multiplayer", "Competitive", "Shooter"],
    "Dota 2": ["MOBA", "Multiplayer", "Strategy", "Free to Play"],
    "Team Fortress 2": ["FPS", "Multiplayer", "Shooter", "Free to Play"],
    "Grand Theft Auto V": ["Action", "Open World", "Multiplayer", "Adventure"],
    "The Witcher 3: Wild Hunt": ["RPG", "Open World", "Adventure", "Story Rich"],
    "Red Dead Redemption 2": ["Action", "Open World", "Adventure", "Western"],
    "Cyberpunk 2077": ["RPG", "Open World", "Action", "Sci-fi"],
    "Elden Ring": ["Action", "RPG", "Open World", "Souls-like"],
    "Baldur's Gate 3": ["RPG", "Turn-Based", "Story Rich", "Adventure"],
    "Stardew Valley": ["Farming Sim", "RPG", "Indie", "Relaxing"]
}

def get_game_tags(game_name: str, app_id: str = None):
    """Get tags for a game, trying API first, then fallback to common tags."""
    if app_id:
        details = fetch_game_details(app_id)
        if details and details.get("genres"):
            return details["genres"]
    
    # Fallback to common tags
    return COMMON_GAME_TAGS.get(game_name, ["Action", "Adventure"])

# Optionally, add more functions for fetching game details, tags, etc. 