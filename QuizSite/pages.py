# File containing routes to visible pages and similar stuff.
# Can be split into multiple files but importing this file should also load all
# subfiles.
from init import *
from database import Quiz
from database import User
from api import auth
from data_common import AuthorityEnum
from database_functions import get_provider

# @app.route("/favicon.ico")
# def favicon():
#     return send_file("static/favicon.ico","image/vnd.microsoft.icon")
@app.route("/")
def index():
    return redirect(url_for("home"))


@app.route("/home")
def home():
    return render_template("_placeholder.html", user=get_session_user())

@app.route("/signup")
def signup():
    return render_template("register.html", user=get_session_user())

@app.route("/login")
def login():
    return render_template("login.html", user = get_session_user() )
@app.route("/logout")
def logout():
    resp = make_response(redirect(url_for("home")))
    resp.delete_cookie('auth')
    return resp

@app.route("/create_quiz")
def create_quiz():
    return render_template("_placeholder.html",user=get_session_user())

def get_guest_user() -> User:
    u = User()
    u.user_id = 0
    u.name = "Guest"
    u.authority = AuthorityEnum.GUEST
    return u

def get_session_user()-> User | None:
    token = request.cookies.get('auth')
    if token is None:
        return get_guest_user()
    token = auth.token_hash(token)
    user = get_provider().get_user_by_token(token)

    # TODO: Remove this after API User handling is refactored
    if (user is None):
        return get_guest_user()
    if not (user is User):
        user = User.from_id(user['UserId'])

    return user # type: ignore

@app.route("/view_quiz/<quiz_id>")
def view_quiz(quiz_id : int):
    quiz = Quiz.from_id(quiz_id)
    if quiz is None:
        abort(404)
    user = get_session_user()
    owner = User.from_id(quiz.owner_id)
    return render_template("_view-quiz.html", quiz=quiz, owner=owner, user=user)
