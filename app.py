import streamlit as st
import requests
import urllib.parse
import base64

# --- SECRETS MANAGEMENT ---
TMDB_API_KEY = st.secrets["TMDB_API_KEY"]
AMAZON_AFFILIATE_TAG = st.secrets["AMAZON_AFFILIATE_TAG"]
APPLE_AFFILIATE_ID = st.secrets.get("APPLE_AFFILIATE_ID", "default_apple_id")

# --- HELPER FUNCTIONS ---
def get_person_id(person_name):
    url = f"https://api.themoviedb.org/3/search/person?api_key={TMDB_API_KEY}&query={urllib.parse.quote_plus(person_name)}"
    response = requests.get(url)
    if response.status_code == 200:
        results = response.json().get('results', [])
        if results:
            return results[0]['id']
    return None

def get_recommendations(media_type="movie", genre_id=None, actor_name=None, decade=None):
    """Fetches movies OR tv shows based on user preferences."""
    params = {
        "api_key": TMDB_API_KEY,
        "sort_by": "popularity.desc",
        "page": 1
    }
    
    if genre_id:
        params["with_genres"] = genre_id
        
    if actor_name:
        actor_id = get_person_id(actor_name)
        if actor_id:
            # Note: TMDB's discover/tv endpoint handles cast searches slightly differently, but this is the standard approach
            params["with_cast"] = actor_id
        else:
            st.warning(f"Couldn't find someone named '{actor_name}'. Ignoring cast filter.")
            
    if decade and decade != "Any":
        start_year = int(decade)
        end_year = start_year + 9
        # Movies use release_date, TV uses first_air_date
        date_param = "primary_release_date" if media_type == "movie" else "first_air_date"
        params[f"{date_param}.gte"] = f"{start_year}-01-01"
        params[f"{date_param}.lte"] = f"{end_year}-12-31"

    url = f"https://api.themoviedb.org/3/discover/{media_type}"
    response = requests.get(url, params=params)
    
    if response.status_code == 200:
        return response.json().get('results', [])[:5]
    return []

def get_streaming_providers(item_id, media_type="movie", region="JM"):
    """Fetches real-time streaming platforms for Jamaica."""
    url = f"https://api.themoviedb.org/3/{media_type}/{item_id}/watch/providers?api_key={TMDB_API_KEY}"
    response = requests.get(url)
    if response.status_code == 200:
        results = response.json().get('results', {})
        if region in results:
            return results[region].get('flatrate', []) 
    return []

def generate_amazon_book_link(title):
    query = urllib.parse.quote_plus(f"{title} book novel")
    return f"https://www.amazon.com/s?k={query}&tag={AMAZON_AFFILIATE_TAG}"

def generate_streaming_affiliate_link(title, provider_name):
    if "Amazon" in provider_name:
        query = urllib.parse.quote_plus(f"{title} prime video")
        return f"https://www.amazon.com/s?k={query}&tag={AMAZON_AFFILIATE_TAG}"
    elif "Apple" in provider_name:
        query = urllib.parse.quote_plus(title)
        return f"https://tv.apple.com/search?term={query}&at={APPLE_AFFILIATE_ID}"
    else:
        query = urllib.parse.quote_plus(f"watch {title} on {provider_name}")
        return f"https://www.google.com/search?q={query}"


# --- THEMED MASTER WRAPPER ---
st.set_page_config(page_title="Wright Flicks", page_icon="🎬", layout="wide")

def get_base64_of_bin_file(bin_file):
    with open(bin_file, 'rb') as f:
        data = f.read()
    return base64.b64encode(data).decode()

try:
    img_base64 = get_base64_of_bin_file("wrightflicks logo.jpeg")
    themed_style = f"""
    <style>
    [data-testid="stAppViewContainer"] {{
        background: linear-gradient(rgba(18, 18, 18, 0.88), rgba(18, 18, 18, 0.95)), url("data:image/jpeg;base64,{img_base64}");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
        color: #f1f1f1;
        font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
    }}
    [data-testid="stSidebar"] {{ background-color: rgba(18, 18, 18, 0.95); }}
    h1#wright-flicks {{ color: #ffffff !important; font-size: 3.5rem !important; font-weight: 800 !important; margin-top: -30px !important; margin-bottom: 0px !important; }}
    .wright-subhead {{ color: #cccccc; font-size: 1.2rem; margin-bottom: 30px; }}
    div[data-baseweb="select"] > div, div[data-baseweb="input"] > input {{ background-color: #262626 !important; color: #e0e0e0 !important; border-radius: 8px !important; border: 1px solid #3d3d3d !important; }}
    
    /* Radio Button Styling */
    div[role="radiogroup"] {{ margin-bottom: 20px; }}
    div[data-baseweb="radio"] div {{ color: #ffffff !important; font-weight: bold; }}
    
    div.stButton > button {{ background: linear-gradient(145deg, #4d4d4d, #2a2a2a) !important; color: #ffffff !important; font-weight: 700 !important; text-transform: uppercase !important; border: 2px solid #5c5c5c !important; border-radius: 12px !important; box-shadow: inset 2px 2px 5px #6d6d6d, inset -2px -2px 5px #1a1a1a, 3px 3px 10px #000000; transition: all 0.2s ease; width: 100% !important; padding: 10px 0 !important; }}
    div.stButton > button:hover {{ background: linear-gradient(145deg, #5c5c5c, #3a3a3a) !important; border: 2px solid #7a7a7a !important; }}
    .movie-card {{ background-color: rgba(26, 26, 26, 0.85); border-radius: 15px; padding: 20px; box-shadow: inset 3px 3px 10px #000000, 3px 3px 15px rgba(0,0,0,0.7); margin-bottom: 25px; border: 1px solid #333; }}
    .metallic-btn {{ background: linear-gradient(180deg, #4d4d4d 0%, #2a2a2a 100%); border: 1px solid #5c5c5c; border-radius: 8px; padding: 10px; margin: 5px; text-align: center; color: #f1f1f1 !important; font-weight: 700; text-decoration: none !important; display: flex; align-items: center; justify-content: center; gap: 8px; box-shadow: 2px 2px 5px rgba(0,0,0,0.5); font-size: 0.9rem; text-transform: uppercase; }}
    .metallic-btn.amazon {{ border-left: 3px solid #ff9900; }}
    .metallic-btn.apple {{ border-left: 3px solid #f1f1f1; }}
    </style>
    """
    st.markdown(themed_style, unsafe_allow_html=True)
except Exception as e:
    st.error(f"Could not load background image: {e}")


# --- WRIGHT FLICKS MAIN BRANDING HEADER ---
header_col1, header_col2 = st.columns([1, 4])
with header_col1:
    st.image("wrightflicks logo.jpeg", width=150)
with header_col2:
    st.title("Wright Flicks")
    st.markdown('<p class="wright-subhead">Your Curated Cinematic Guide. Tuned for streaming in Jamaica.</p>', unsafe_allow_html=True)


# --- BRANDED USER INPUTS ---
# NEW: Media Type Toggle
media_choice = st.radio("What are you looking for?", ["Movies", "TV Series"], horizontal=True)
media_type_api = "tv" if media_choice == "TV Series" else "movie"

col1, col2, col3 = st.columns(3)
with col1:
    # Genres dynamically change based on Movie vs TV
    if media_type_api == "movie":
        genres = {"Any": None, "Action": 28, "Comedy": 35, "Drama": 18, "Sci-Fi": 878, "Thriller": 53, "Horror": 27}
    else:
        genres = {"Any": None, "Action & Adventure": 10759, "Comedy": 35, "Drama": 18, "Sci-Fi & Fantasy": 10765, "Mystery": 9648, "Animation": 16}
    selected_genre = st.selectbox("Genre", list(genres.keys()))

with col2:
    decades = ["Any", "2020", "2010", "2000", "1990", "1980"]
    selected_decade = st.selectbox("Decade", decades)

with col3:
    selected_actor = st.text_input("Starring (optional)", placeholder="e.g., Keanu Reeves")

# --- EXECUTION BUTTON ---
if st.button("Discover"):
    genre_id = genres[selected_genre]
    
    with st.spinner(f'Scouring the {media_choice.lower()} database...'):
        results = get_recommendations(media_type=media_type_api, genre_id=genre_id, actor_name=selected_actor, decade=selected_decade)
    
    if results:
        st.markdown("---")
        for item in results:
            
            # Unify titles (Movies use 'title', TV uses 'name')
            display_title = item.get('title', item.get('name', 'Unknown Title'))
            
            # --- THEMED CARD (Using custom HTML) ---
            poster_url = f"https://image.tmdb.org/t/p/w500{item['poster_path']}" if item.get('poster_path') else "https://via.placeholder.com/500x750.png?text=No+Poster"
            
            # No indentation here to prevent the Markdown code block bug!
            item_card_html = f"""
<div class="movie-card">
    <div style="display: flex; gap: 20px;">
        <img src="{poster_url}" width="180" style="border-radius: 10px; box-shadow: 2px 2px 10px rgba(0,0,0,0.5);">
        <div style="flex: 1;">
            <h2 style="color:#ffffff; margin-top:0;">{display_title}</h2>
            <p style="color:#cccccc; font-size: 1rem;">{item['overview']}</p>
            <p style="font-size:1.1rem; color:#f1f1f1;"><b>Rating:</b> {item['vote_average']}/10</p>
        </div>
    </div>
    <h3 style="color:#ffffff; margin-top: 25px;">Take Action</h3>
    <div style="display: flex; flex-wrap: wrap; gap: 10px;">
"""
            
            # Add Book Affiliate Button
            book_link = generate_amazon_book_link(display_title)
            item_card_html += f'<a href="{book_link}" target="_blank" class="metallic-btn amazon">📚 Buy Book/Novel</a>'
            
            # Streaming Links (Pass the correct media_type to the provider search)
            providers = get_streaming_providers(item['id'], media_type=media_type_api, region="JM")
            
            if providers:
                # Check for Amazon Prime
                for provider in providers:
                    if "Amazon" in provider['provider_name']:
                        stream_link = generate_streaming_affiliate_link(display_title, provider['provider_name'])
                        item_card_html += f'<a href="{stream_link}" target="_blank" class="metallic-btn amazon">📺 Stream Prime</a>'
                
                # Check for Apple TV+ 
                for provider in providers:
                    if "Apple" in provider['provider_name']:
                        stream_link = generate_streaming_affiliate_link(display_title, provider['provider_name'])
                        item_card_html += f'<a href="{stream_link}" target="_blank" class="metallic-btn apple"> Watch Apple TV</a>'
            
            else:
                item_card_html += '<p style="font-style:italic; color:#999; margin-top:10px;">*Not currently available on major streaming subscriptions in Jamaica.*</p>'

            # Close the HTML card
            item_card_html += """
    </div>
</div>
"""
            
            # Render the complete themed HTML card
            st.markdown(item_card_html, unsafe_allow_html=True)
            
    else:
        st.warning(f"No {media_choice.lower()} found! Try broadening your search.")
