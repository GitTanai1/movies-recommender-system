import pandas as pd
import os
from dotenv import load_dotenv
import requests
import streamlit as st
import pickle
import time

load_dotenv()
api_key = os.getenv("TMDB_API_KEY")
if not api_key:
    st.error("API Key not found. Check your .env file.")
    st.stop()
#def fetch_poster(movie_id):

 #       response = requests.get('https://api.themoviedb.org/3/movie/{}?api_key={api_key}&language=en-US'.format(movie_id))

 #       data = response.json()
 #       st.text(data)
 #       st.text('https://api.themoviedb.org/3/movie/{}?api_key={api_key}&language=en-US'.format(movie_id))
 #       return "https://image.tmdb.org/t/p/w500"+data['poster_path']
#st.write("API KEY:",api_key)
#def fetch_poster(movie_id):

#    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={api_key}&language=en-US"

#    response = requests.get(url)
#    data = response.json()

    # Debug print (optional)
 #   st.text(data)

 #   if 'poster_path' in data and data['poster_path']:
   #     return "https://image.tmdb.org/t/p/w500" + data['poster_path']
  #  else:
   #     return None

@st.cache_data
def fetch_poster(movie_id):

    url = f"https://api.themoviedb.org/3/movie/{movie_id}"
    params = {"api_key": api_key}
    headers = {"User-Agent": "Mozilla/5.0"}

    for _ in range(5):   # retry 5 times
        try:
            response = requests.get(url, params=params, headers=headers, timeout=10)

            if response.status_code == 200:
                data = response.json()
                if data.get("poster_path"):
                    return "https://image.tmdb.org/t/p/w500" + data["poster_path"]

        except:
            pass

        time.sleep(1)

    return None

def recommend(movie):
    movie_index = movies[movies['title'] == movie].index[0]
    distances = similarity[movie_index]

    movies_list = sorted(
        list(enumerate(distances)),
        reverse=True,
        key=lambda x: x[1]
    )[1:6]

    recommended_movies = []
    recommended_movies_posters = []

    for i in movies_list:
        movie_id = movies.iloc[i[0]].movie_id
        title = movies.iloc[i[0]]['title']

        recommended_movies.append(title)

        # Direct image URL without API call
        poster_url = f"https://image.tmdb.org/t/p/w500"
        full_poster = fetch_poster(movie_id)

        recommended_movies_posters.append(full_poster)

    return recommended_movies, recommended_movies_posters

movies_dict = pickle.load(open('movie_dict.pkl', 'rb'))
movies= pd.DataFrame(movies_dict)
similarity = pickle.load(open('similarity.pkl','rb'))

st.title('Movie Recommender System')

selected_movie = st.selectbox(
   'Select a movie:',
    movies['title'].values
)

if st.button('Recommend'):
    names,posters = recommend(selected_movie)

    cols = st.columns(5)
    placeholder = "https://via.placeholder.com/500x750?text=No+Image"

    for idx, col in enumerate(cols):
        with col:
            st.markdown(f"**{names[idx]}**")
            poster = posters[idx] if posters[idx] else placeholder
            st.image(poster)

