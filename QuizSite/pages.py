# File containing routes to visible pages and similar stuff.
# Can be split into multiple files but importing this file should also load all
# subfiles.
from os import abort
from init import *
from database import Quiz
from database import User
from database import ChoiceQuestion
from database import ResponseQuestion
from database import Question
from database import ChoiceOption
from flask import Flask, render_template, abort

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
    return render_template("auth_demo.html")

@app.route("/create_quiz")
def create_quiz():
    return render_template("_placeholder.html")

# not an actual usable function
def get_session_user()-> User:
    user = User()

    user.user_id = 1
    user.name = "Mock"
    user.time_created = int()
    user.settings = {}
    user.authority = 1

    return user



@app.route("/play-solo/<int:quiz_id>")
def play_solo(quiz_id):

    quiz = Quiz.from_id(quiz_id)

    if quiz is None:
        abort(404, "Quiz not found")

    questions = []

    # Convert Python question objects into dictionaries
    # that can safely be sent to the frontend.
    for question in quiz.questions:

        if isinstance(question, ChoiceQuestion):

            questions.append({
                "text": question.text,
                "keyword": "choice",
                "options": [
                    {
                        "text": option.text
                    }
                    for option in question.options
                    if option.text.strip() != ""
                ]
            })

        elif isinstance(question, ResponseQuestion):

            questions.append({
                "text": question.text,
                "keyword": "response"
            })

    return render_template(
        "_play_solo.html",
        quiz_title=quiz.title,
        questions=questions
    )
