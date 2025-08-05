import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from collections import Counter
import numpy as np

def analyze_user_preferences(games_df, get_game_tags_func):
    """Analyze user's game preferences based on their library."""
    all_tags = []
    for _, game in games_df.iterrows():
        tags = get_game_tags_func(game["name"], str(game["appid"]))
        # Weight tags by playtime
        weight = max(1, int(game["playtime_forever"] / 60))  # hours played
        all_tags.extend(tags * weight)
    
    tag_counts = Counter(all_tags)
    return dict(tag_counts.most_common(20))

def create_recommendations(user_games_df, user_preferences, get_game_tags_func, top_n=10):
    """
    Create game recommendations based on user preferences.
    Returns games the user doesn't own, sorted by similarity to their preferences.
    """
    # Sample popular games for recommendations (in a real app, you'd have a full game database)
    popular_games = [
        {"name": "Elden Ring", "appid": "1245620", "tags": ["Action", "RPG", "Open World", "Souls-like"]},
        {"name": "Baldur's Gate 3", "appid": "1086940", "tags": ["RPG", "Turn-Based", "Story Rich", "Adventure"]},
        {"name": "Cyberpunk 2077", "appid": "1091500", "tags": ["RPG", "Open World", "Action", "Sci-fi"]},
        {"name": "Red Dead Redemption 2", "appid": "1174180", "tags": ["Action", "Open World", "Adventure", "Western"]},
        {"name": "The Witcher 3: Wild Hunt", "appid": "292030", "tags": ["RPG", "Open World", "Adventure", "Story Rich"]},
        {"name": "Stardew Valley", "appid": "413150", "tags": ["Farming Sim", "RPG", "Indie", "Relaxing"]},
        {"name": "Hollow Knight", "appid": "367520", "tags": ["Metroidvania", "Indie", "Adventure", "Difficult"]},
        {"name": "Celeste", "appid": "504230", "tags": ["Indie", "Platformer", "Difficult", "Pixel Graphics"]},
        {"name": "Disco Elysium", "appid": "632470", "tags": ["RPG", "Story Rich", "Detective", "Indie"]},
        {"name": "Outer Wilds", "appid": "753640", "tags": ["Adventure", "Indie", "Exploration", "Space"]},
        {"name": "Hades", "appid": "1145360", "tags": ["Action", "Roguelike", "Indie", "Greek Mythology"]},
        {"name": "Death Stranding", "appid": "1190460", "tags": ["Action", "Adventure", "Open World", "Sci-fi"]},
        {"name": "Control", "appid": "870780", "tags": ["Action", "Adventure", "Supernatural", "Third Person"]},
        {"name": "Sekiro: Shadows Die Twice", "appid": "814380", "tags": ["Action", "Souls-like", "Difficult", "Samurai"]},
        {"name": "Resident Evil 4", "appid": "2050650", "tags": ["Action", "Horror", "Survival Horror", "Third Person"]}
    ]
    
    # Get user's owned game names
    owned_games = set(user_games_df["name"].str.lower())
    
    # Filter out games the user already owns
    recommendations = []
    for game in popular_games:
        if game["name"].lower() not in owned_games:
            # Calculate similarity score based on tag overlap
            game_tags = set(game["tags"])
            user_tag_set = set(user_preferences.keys())
            
            # Calculate Jaccard similarity
            intersection = len(game_tags.intersection(user_tag_set))
            union = len(game_tags.union(user_tag_set))
            similarity = intersection / union if union > 0 else 0
            
            # Weight by user preference scores
            weighted_score = 0
            for tag in game_tags:
                if tag in user_preferences:
                    weighted_score += user_preferences[tag]
            
            recommendations.append({
                "name": game["name"],
                "appid": game["appid"],
                "tags": game["tags"],
                "similarity_score": similarity,
                "weighted_score": weighted_score,
                "final_score": similarity * weighted_score
            })
    
    # Sort by final score and return top recommendations
    recommendations.sort(key=lambda x: x["final_score"], reverse=True)
    return recommendations[:top_n]

def recommend_games(user_games_df, get_game_tags_func, top_n=10):
    """Main recommendation function."""
    if user_games_df.empty:
        return []
    
    # Analyze user preferences
    user_preferences = analyze_user_preferences(user_games_df, get_game_tags_func)
    
    # Generate recommendations
    recommendations = create_recommendations(user_games_df, user_preferences, get_game_tags_func, top_n)
    
    return recommendations 