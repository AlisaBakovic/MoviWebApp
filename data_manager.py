from models import db, User, Movie
from dotenv import load_dotenv
import os
import requests

load_dotenv()
OMDB_API_KEY = os.getenv('OMDB_API_KEY')


class DataManager:
    def get_users(self):
        return User.query.all()

    def add_user(self, name):
        clean_name = (name or "").strip()
        if not clean_name:
            return None

        new_user = User(name=clean_name)

        db.session.add(new_user)
        db.session.commit()
        return new_user

    def update_user_name(self, user_id, new_name):
        user = db.session.get(User, user_id)
        clean_name = (new_name or "").strip()

        if not user or not clean_name:
            return False

        user.name = clean_name
        db.session.commit()
        return True

    def fetch_movie_info(self, name):
        clean_name = (name or "").strip()
        if not clean_name or not OMDB_API_KEY:
            return None

        try:
            response = requests.get(
                "https://www.omdbapi.com/",
                params={"t": clean_name, "apikey": OMDB_API_KEY},
                timeout=10,
            )
            response.raise_for_status()
            data = response.json()
        except requests.RequestException:
            return None

        if data.get("Response") != "True":
            return None

        raw_year = str(data.get("Year") or "")
        year = int(raw_year[:4]) if raw_year[:4].isdigit() else None
        if year is None:
            return None

        poster_url = data.get("Poster")
        return {
            "name": data.get("Title"),
            "director": data.get("Director"),
            "year": year,
            "poster_url": poster_url if poster_url and poster_url != "N/A" else None,
        }

    def add_movie(self, user_id, movie_name):

        info = self.fetch_movie_info(movie_name)

        if info:
            new_movie = Movie(
                name=info['name'],
                director=info['director'],
                year=info['year'],
                poster_url=info['poster_url'],
                user_id=user_id
            )

            db.session.add(new_movie)
            db.session.commit()
            return new_movie
        return None

    def update_movie_title(self, movie_id, new_name):

        movie = db.session.get(Movie, movie_id)
        clean_name = (new_name or "").strip()

        if not movie or not clean_name:
            return False

        movie.name = clean_name
        db.session.commit()
        return True

    def delete_movie(self, movie_id):

        movie = db.session.get(Movie, movie_id)

        if not movie:
            return False

        db.session.delete(movie)
        db.session.commit()

