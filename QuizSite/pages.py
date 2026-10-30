# File containing routes to visible pages and similar stuff.
# Can be split into multiple files but importing this file should also load all
# subfiles.
from init import *
from database import Quiz
from database import User
from datetime import datetime

# @app.route("/favicon.ico")
# def favicon():
#     return send_file("static/favicon.ico","image/vnd.microsoft.icon")
@app.route("/")
def index():
    return redirect(url_for("home"))


@app.route("/home")
def home():
    return render_template("_placeholder.html")

@app.route("/signup")
def signup():
    return render_template("_placeholder.html")

@app.route("/login")
def login():
    return render_template("_placeholder.html")

@app.route("/create_quiz")
def create_quiz():
    return render_template("_placeholder.html")

@app.route("/view_quiz/<quiz_id>")
def view_quiz(quiz_id : int):
    # this like doesn't work for now
    quiz = Quiz.from_id(quiz_id)
    user = Quiz.get_session_user()
    quiz.time_created = datetime.fromtimestamp(int(quiz.time_created))
    owner = User.from_id(quiz.owner_id)
    return render_template("_view-quiz.html", quiz=quiz, owner=owner, user=user)
