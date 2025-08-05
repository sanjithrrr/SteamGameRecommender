import streamlit as st
from steam_api import fetch_owned_games, get_game_tags
from recommender import recommend_games
import pandas as pd
from collections import Counter

st.set_page_config(page_title="Steam Game Recommender", layout="wide")

st.title("🎮 Steam Game Recommender")

st.sidebar.header("Steam Account")
steam_id = st.sidebar.text_input("Enter your Steam ID")
api_key = st.sidebar.text_input("Enter your Steam API Key", type="password")

if steam_id and api_key:
    st.success("Ready to fetch your Steam data!")
    # Fetch user's owned games
    games_df = fetch_owned_games(steam_id, api_key)
    st.header("🏆 Your Top Played Games")
    if not games_df.empty:
        # Sort by playtime and get top 3
        games_df = games_df.sort_values(by="playtime_forever", ascending=False)
        games_df["playtime_hours"] = (games_df["playtime_forever"] / 60).round(1)
        
        # Display top 3 games in podium style
        top_3_games = games_df.head(3)
        
        if len(top_3_games) >= 3:
            # Create podium layout
            col1, col2, col3 = st.columns([1, 1, 1])
            
            # 2nd Place (Left)
            with col1:
                st.markdown("### 🥈 2nd Place")
                game = top_3_games.iloc[1]
                image_url = f"https://cdn.cloudflare.steamstatic.com/steam/apps/{game['appid']}/header.jpg"
                st.image(image_url, width=200, use_column_width=True)
                st.markdown(f"**{game['name']}**")
                st.markdown(f"*{game['playtime_hours']} hours*")
            
            # 1st Place (Center - Larger)
            with col2:
                st.markdown("### 🥇 1st Place")
                game = top_3_games.iloc[0]
                image_url = f"https://cdn.cloudflare.steamstatic.com/steam/apps/{game['appid']}/header.jpg"
                st.image(image_url, width=250, use_column_width=True)
                st.markdown(f"**{game['name']}**")
                st.markdown(f"*{game['playtime_hours']} hours*")
            
            # 3rd Place (Right)
            with col3:
                st.markdown("### 🥉 3rd Place")
                game = top_3_games.iloc[2]
                image_url = f"https://cdn.cloudflare.steamstatic.com/steam/apps/{game['appid']}/header.jpg"
                st.image(image_url, width=200, use_column_width=True)
                st.markdown(f"**{game['name']}**")
                st.markdown(f"*{game['playtime_hours']} hours*")
        
        else:
            st.info("Not enough games to create a podium display.")
        
        # Analyze favorite genres/tags
        st.header("Your Favorite Genres/Tags")
        top_games = games_df.head(10)  # Analyze top 10 games
        all_tags = []
        for _, game in top_games.iterrows():
            tags = get_game_tags(game["name"], str(game["appid"]))
            # Weight tags by playtime
            weight = int(game["playtime_forever"] / 60)  # hours played
            all_tags.extend(tags * weight)
        
        if all_tags:
            tag_counts = Counter(all_tags)
            top_tags = dict(tag_counts.most_common(8))  # Limit to 8 for better visualization
            
            # Calculate percentages
            total_weight = sum(top_tags.values())
            tag_percentages = {tag: (count / total_weight) * 100 for tag, count in top_tags.items()}
            
            # Display detailed breakdown
            st.subheader("📊 Genre Breakdown")
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**Top Genres by Playtime:**")
                for i, (tag, percentage) in enumerate(list(tag_percentages.items())[:4]):
                    st.write(f"• **{tag}**: {percentage:.1f}%")
            
            with col2:
                st.write("**Additional Genres:**")
                for i, (tag, percentage) in enumerate(list(tag_percentages.items())[4:]):
                    st.write(f"• **{tag}**: {percentage:.1f}%")
        else:
            st.info("Unable to analyze genres at this time.")

        # Generate and display recommendations
        st.header("Recommended Games")
        with st.spinner("Generating personalized recommendations..."):
            recommendations = recommend_games(games_df, get_game_tags, top_n=8)
        
        if recommendations:
            st.write("Based on your gaming preferences, here are some games you might enjoy:")
            
            # Calculate max score for normalization
            max_score = max([rec['final_score'] for rec in recommendations]) if recommendations else 1
            
            # Display recommendations with images
            for i, rec in enumerate(recommendations):
                # Create columns for image and info
                col1, col2 = st.columns([1, 3])
                
                with col1:
                    # Display game image from Steam CDN
                    image_url = f"https://cdn.cloudflare.steamstatic.com/steam/apps/{rec['appid']}/header.jpg"
                    st.image(image_url, width=200, use_column_width=True)
                
                with col2:
                    st.subheader(rec["name"])
                    st.write(f"**Genres:** {', '.join(rec['tags'][:3])}")
                    st.write(f"**Steam Store:** [View on Steam](https://store.steampowered.com/app/{rec['appid']})")
                    
                    # Calculate match percentage based on normalized score
                    match_percentage = (rec['final_score'] / max_score) * 100
                    st.progress(match_percentage / 100)
                    st.write(f"*Match: {match_percentage:.1f}%*")
                
                st.divider()
        else:
            st.info("Unable to generate recommendations at this time.")
    else:
        st.info("No games found or unable to fetch data. Please check your Steam ID/API Key.")
else:
    st.warning("Please enter your Steam ID and API Key to get started.") 