import os

from flask import Flask, render_template, request, redirect
from data_manager import DataManager
from models import db, Movie, User

app = Flask(__name__, static_folder="public/static", static_url_path="/static")

database_url = os.environ.get("DATABASE_URL") or os.environ.get("POSTGRES_URL")
if os.environ.get("VERCEL") and not database_url:
    raise RuntimeError("Set DATABASE_URL or POSTGRES_URL to a persistent Postgres database on Vercel.")

if database_url and database_url.startswith(("postgres://", "postgresql://")):
    database_url = database_url.replace("postgres://", "postgresql+psycopg://", 1)
    database_url = database_url.replace("postgresql://", "postgresql+psycopg://", 1)

app.config["SQLALCHEMY_DATABASE_URI"] = database_url or "sqlite:///movieweb.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
if database_url and database_url.startswith("postgresql+psycopg://"):
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {"pool_pre_ping": True, "pool_size": 1, "max_overflow": 0}

db.init_app(app)
data_manager = DataManager()

with app.app_context():
    db.create_all()


@app.route("/")
def index():
    users = data_manager.get_users()
    return render_template("index.html", users=users)


@app.route("/users")
def list_users():
    users = data_manager.get_users()
    return render_template("users.html", users=users)


@app.route("/users", methods=["POST"])
def create_users():
    name = request.form.get("name")
    data_manager.add_user(name)
    return redirect("/")


@app.route("/users/<int:user_id>/update", methods=["POST"])
def update_user(user_id):
    data_manager.update_user_name(user_id, request.form.get("name"))
    return redirect("/")


@app.route("/users/<int:user_id>/movies", methods=["GET"])
def user_movies(user_id):

    try:
        user = db.session.get(User, user_id)
        if not user:
            return render_template("404.html"), 404
        movies = Movie.query.filter_by(user_id=user_id).all()
        return render_template("movies.html", user=user, movies=movies)
    except Exception:
        app.logger.exception("Error fetching the user's movies")
        return render_template("500.html"), 500


@app.route("/users/<int:user_id>/movies", methods=["POST"])
def add_movie(user_id):

    name = request.form.get("name")
    data_manager.add_movie(user_id, name)

    return redirect(f"/users/{user_id}/movies")


@app.route("/users/<int:user_id>/movies/<int:movie_id>/update", methods=["POST"])
def update_movie(user_id, movie_id):

    new_name = request.form.get("name")

    data_manager.update_movie_title(movie_id, new_name)

    return redirect(f"/users/{user_id}/movies")


@app.route("/users/<int:user_id>/movies/<int:movie_id>/delete", methods=["POST"])
def delete_movie(user_id, movie_id):

    data_manager.delete_movie(movie_id)
    return redirect(f"/users/{user_id}/movies")


@app.errorhandler(404)
def page_not_found(e):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(port=5001)
