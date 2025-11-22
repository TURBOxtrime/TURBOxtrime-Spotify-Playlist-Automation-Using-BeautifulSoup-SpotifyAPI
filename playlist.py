import os
from dotenv import load_dotenv
from bs4 import BeautifulSoup
import spotipy
from spotipy.oauth2 import SpotifyOAuth
import requests

# Load environment variables
load_dotenv()

# Spotify credentials from .env
client_id = os.getenv("SPOTIFY_CLIENT_ID")
client_secret = os.getenv("SPOTIFY_CLIENT_SECRET")
username = os.getenv("SPOTIFY_USERNAME")
redirect_uri = os.getenv("SPOTIFY_REDIRECT_URI")

# Ask user for date
date = input("Which year do you want to travel to? (Format: YYYY-MM-DD): ")
year = int(date[:4])

# Scrap Billboard data
header = {"User-Agent": "Mozilla/5.0"}
url = f"https://www.billboard.com/charts/hot-100/{date}"
response = requests.get(url=url, headers=header)

if response.status_code != 200:
    print("Failed to fetch Billboard data. Check the date or your internet connection.")
    exit()

soup = BeautifulSoup(response.text, 'html.parser')
song_tags = soup.select("li ul li h3")
song_names = [song.getText().strip() for song in song_tags]

print(f"Found {len(song_names)} songs.")

# Spotify API setup
sp = spotipy.Spotify(
    auth_manager=SpotifyOAuth(
        scope="playlist-modify-private",
        redirect_uri=redirect_uri,
        client_id=client_id,
        client_secret=client_secret,
        show_dialog=True,
        cache_path="token.txt"
    )
)

user_id = sp.current_user()["id"]
song_uris = []

# Search every song on Spotify
for song in song_names:
    result = sp.search(q=f"track:{song} year:{year}", type="track")
    try:
        uri = result["tracks"]["items"][0]["uri"]
        song_uris.append(uri)
    except IndexError:
        print(f"{song} not found on Spotify. Skipped.")

# Create playlist
playlist = sp.user_playlist_create(
    user=user_id,
    name=f"{date} Billboard Hot 100",
    public=False,
    description=f"Top Billboard songs from {date}"
)

# Add tracks to playlist
sp.playlist_add_items(playlist_id=playlist["id"], items=song_uris)

print("Playlist created successfully!")
print(f"Playlist name: {playlist['name']}")
print(f"Total songs added: {len(song_uris)}")
