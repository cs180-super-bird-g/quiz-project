# File containing routes to visible pages and similar stuff.
# Can be split into multiple files but importing this file should also load all
# subfiles.
from init import *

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