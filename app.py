import streamlit as st
import requests
import urllib.parse

# --- SECRETS MANAGEMENT ---
# This pulls your private keys from the .streamlit/secrets.toml file safely
TMDB_API_KEY = st.secrets["TMDB_API_KEY"]
AMAZON_AFFILIATE_TAG = st.secrets["AMAZON_AFFILIATE_TAG"]
APPLE_AFFILIATE_ID = st.secrets.get("APPLE_AFFILIATE_ID", "default_apple_id")

# --- HELPER FUNCTIONS ---
def get_person_id(person_name):
    """Fetches the TMDB ID for a given actor or director name."""
    url = f"https://api.themoviedb.org/3/search/person?api_key={TMDB_API_KEY}&query={urllib.parse.quote_plus(person_name)}"
    response = requests.get(url)
    if response.status_code == 200:
        results = response.json().get('results', [])
        if results:
            return results[0]['id']
    return None

def get_recommendations(genre_id=None, actor_name=None, decade=None):
    """Fetches movies blending genre, cast, and release decade."""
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
            params["with_cast"] = actor_id
        else:
            st.warning(f"Couldn't find an actor named '{actor_name}'. Ignoring cast filter.")
            
    if decade and decade != "Any":
        start_year = int(decade)
        end_year = start_year + 9
        params["primary_release_date.gte"] = f"{start_year}-01-01"
        params["primary_release_date.lte"] = f"{end_year}-12-31"

    url = "https://api.themoviedb.org/3/discover/movie"
    response = requests.get(url, params=params)
    
    if response.status_code == 200:
        return response.json().get('results', [])[:5]
    return []

def get_streaming_providers(movie_id, region="JM"):
    """Fetches real-time streaming platforms. Defaulting to JM (Jamaica)."""
    url = f"https://api.themoviedb.org/3/movie/{movie_id}/watch/providers?api_key={TMDB_API_KEY}"
    response = requests.get(url)
    if response.status_code == 200:
        results = response.json().get('results', {})
        if region in results:
            return results[region].get('flatrate', []) 
    return []

def generate_amazon_book_link(movie_title):
    """Generates Amazon affiliate link for the book."""
    query = urllib.parse.quote_plus(f"{movie_title} book novel")
    return f"https://www.amazon.com/s?k={query}&tag={AMAZON_AFFILIATE_TAG}"

def generate_streaming_affiliate_link(movie_title, provider_name):
    """Routes the user to the correct affiliate program based on provider."""
    if "Amazon" in provider_name:
        query = urllib.parse.quote_plus(f"{movie_title} prime video")
        return f"https://www.amazon.com/s?k={query}&tag={AMAZON_AFFILIATE_TAG}"
    elif "Apple" in provider_name:
        query = urllib.parse.quote_plus(movie_title)
        return f"https://tv.apple.com/search?term={query}&at={APPLE_AFFILIATE_ID}"
    else:
        query = urllib.parse.quote_plus(f"watch {movie_title} on {provider_name}")
        return f"https://www.google.com/search?q={query}"

# --- STREAMLIT UI ---
st.set_page_config(page_title="Wright Flicks", page_icon="🎬", layout="centered")

# Display your custom logo
st.image("wrightflicks logo.jpeg", use_container_width=True)

st.title("Wright Flicks")
st.write("Your Curated Cinematic Guide. Tune your preferences to find the perfect movie, see where it's streaming in Jamaica, and grab the source material.")
st.markdown("---")

# User Inputs
st.write("### Tune Your Preferences")
col1, col2, col3 = st.columns(3)

with col1:
    genres = {"Any": None, "Action": 28, "Comedy": 35, "Drama": 18, "Sci-Fi": 878, "Romance": 10749, "Thriller": 53, "Horror": 27}
    selected_genre = st.selectbox("Genre", list(genres.keys()))

with col2:
    decades = ["Any", "2020", "2010", "2000", "1990", "1980", "1970"]
    selected_decade = st.selectbox("Decade", decades)

with col3:
    selected_actor = st.text_input("Must star (optional)", placeholder="e.g., Keanu Reeves")

# Execution Button
if st.button("Find My Match"):
    genre_id = genres[selected_genre]
    
    with st.spinner('Scouring the database...'):
        movies = get_recommendations(genre_id=genre_id, actor_name=selected_actor, decade=selected_decade)
    
    if movies:
        st.markdown("---")
        for movie in movies:
            img_col, details_col = st.columns([1, 2])
            
            with img_col:
                if movie.get('poster_path'):
                    poster_url = f"https://image.tmdb.org/t/p/w500{movie['poster_path']}"
                    st.image(poster_url, use_container_width=True)
            
            with details_col:
                st.subheader(movie['title'])
                st.write(movie['overview'])
                st.write(f"**Rating:** {movie['vote_average']}/10  |  **Release:** {movie.get('release_date', 'N/A')}")
                
                st.write("### Take Action:")
                
                # 1. Book Monetization
                book_link = generate_amazon_book_link(movie['title'])
                st.markdown(f"📚 **[Buy the Book or Graphic Novel on Amazon]({book_link})**")
                
                # 2. Streaming Monetization
                st.write("**📺 Stream it now on:**")
                providers = get_streaming_providers(movie['id'], region="JM")
                
                if providers:
                    for provider in providers:
                        provider_name = provider['provider_name']
                        stream_link = generate_streaming_affiliate_link(movie['title'], provider_name)
                        
                        if provider.get('logo_path'):
                            logo_url = f"https://image.tmdb.org/t/p/w45{provider['logo_path']}"
                            st.markdown(f"<img src='{logo_url}' width='20' style='vertical-align: middle; border-radius: 3px;'>  <a href='{stream_link}' target='_blank'>{provider_name}</a>", unsafe_allow_html=True)
                        else:
                            st.markdown(f"- [{provider_name}]({stream_link})")
                else:
                    st.write("*Not currently available on major streaming subscriptions right now.*")
            
            st.markdown("---")
    else:

        st.warning("No movies found matching those exact preferences. Try broadening your search!")
