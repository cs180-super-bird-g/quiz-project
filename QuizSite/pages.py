# File containing routes to visible pages and similar stuff.
# Can be split into multiple files but importing this file should also load all
# subfiles.
from os import abort
from init import *
from database import Quiz, VisibilityEnum
from database import Question, ChoiceOption, ChoiceQuestion, ResponseQuestion
from database import User
from database import ChoiceQuestion
from database import ResponseQuestion
from database import Question
from database import ChoiceOption
from flask import Flask, render_template, abort
from api import auth
from data_common import AuthorityEnum
from database_functions import get_provider

def render_base_template(template_name : str, **kwargs):
    """Renders a template while also including common information"""
    user = get_session_user()
    return render_template(template_name, user=user, **kwargs)

# @app.route("/favicon.ico")
# def favicon():
#     return send_file("static/favicon.ico","image/vnd.microsoft.icon")
@app.route("/")
def index():
    return redirect(url_for("home"))


@app.route("/home")
def home():
    return render_base_template("_placeholder.html")

@app.route("/signup")
def signup():
    return render_base_template("register.html")

@app.route("/login")
def login():
    return render_base_template("login.html" )
@app.route("/logout")
def logout():
    resp = make_response(redirect(url_for("home")))
    resp.delete_cookie('auth')
    return resp

@app.route("/create_quiz", methods=["GET"])
def create_quiz():
    user = get_session_user()
    owner_id = user.user_id
    title = "New Quiz"
    quiz = Quiz.new_quiz(title, owner_id)
    quiz.visibility = VisibilityEnum.PRIVATE
    quiz.update_record()
    return redirect(url_for("edit_quiz", quiz_id=quiz.quiz_id))

@app.route("/edit_quiz/<int:quiz_id>", methods=["GET", "POST"])
def edit_quiz(quiz_id : int = None):
    
    quiz = Quiz.from_id(quiz_id)
    if not quiz:
        abort(404)
    user = get_session_user()
    if (quiz.owner_id != user.user_id):
        abort(403)

    if request.method == "POST":
        new_title = request.form.get("quiz-title")
        if new_title:
            quiz.title = new_title
            quiz.update_record()
        new_visibility = request.form.get("quiz-visibility")
        if new_visibility:
            quiz.visibility = VisibilityEnum[new_visibility]
            quiz.update_record()
            return redirect(url_for("view_quiz", quiz_id=quiz_id))
    return render_base_template("_edit-quiz.html", quiz=quiz, quiz_id=quiz.quiz_id)

@app.route("/add_new_question/<int:quiz_id>", methods=["GET", "POST"])
@app.route("/add_new_question/<int:quiz_id>/<int:question_id>", methods=["GET", "POST"])
def add_question(quiz_id: int, question_id: int = None):
    
    quiz = Quiz.from_id(quiz_id)
    if not quiz:
        abort(404)
    user = get_session_user()
    if (quiz.owner_id != user.user_id):
        abort(403)

    answer_type = "multiple-choice"
    list_of_questions = quiz.questions
    if question_id is not None and 0 <= question_id < len(list_of_questions):
        current_question = list_of_questions[question_id]
        if isinstance(current_question, ResponseQuestion):
            answer_type = "fill-in-the-blank"
        elif isinstance(current_question, ChoiceQuestion):
            if len(current_question.options) == 2 and {option.text.lower() for option in current_question.options} == {"true", "false"}:
                answer_type = "true-false"
            else:
                answer_type = "multiple-choice"
    else:
        current_question = None

    if request.method == "POST":
        question_text = request.form.get("question_text")
        answer_type = request.form.get("answer_type")

        if answer_type == "multiple-choice":
            new_question = ChoiceQuestion()
            new_question.text = question_text
            # always append correct answer first, then append wrong answers
            correct_answer = request.form.get("multiple-choice-correct-answer")
            new_answer = ChoiceOption()
            new_answer.text = correct_answer
            new_answer.is_correct = True
            new_question.options.append(new_answer)

            total_wrong_answers = int(request.form.get("multiple-choice-wrong-answer-total"))
            wrong_answer = [request.form.get(f"multiple-choice-wrong-answer{i}") for i in range(1, total_wrong_answers + 1)]
            for wrong in wrong_answer:
                if wrong:
                    new_wrong_answer = ChoiceOption()
                    new_wrong_answer.text = wrong
                    new_wrong_answer.is_correct = False
                    new_question.options.append(new_wrong_answer)

        elif answer_type == "true-false":
            new_question = ChoiceQuestion()
            new_question.text = question_text
            correct_answer = ChoiceOption()
            wrong_answer = ChoiceOption()
            if request.form.get("true_false_answer") == "true":
                correct_answer.text = "True"
                correct_answer.is_correct = True
                wrong_answer.text = "False"
                wrong_answer.is_correct = False
            else:
                correct_answer.text = "False"
                correct_answer.is_correct = True
                wrong_answer.text = "True"
                wrong_answer.is_correct = False

            new_question.options.append(correct_answer)
            new_question.options.append(wrong_answer)

        elif answer_type == "fill-in-the-blank":
            new_question = ResponseQuestion()
            new_question.text = question_text
            total_correct_keywords = int(request.form.get("fill-in-the-blank-correct-keyword-total"))
            correct_answer = [request.form.get(f"fill_in_the_blank_answer{i}") for i in range(1, total_correct_keywords + 1)]

            for answer in correct_answer:
                if answer:
                    new_question.answers.append(answer)

        # some logic to save new question to quiz 
        # from edit
        if question_id is not None and 0 <= question_id < len(list_of_questions):
            quiz.questions[question_id] = new_question
        # from add
        else:
            quiz.questions.append(new_question)
            if len(quiz.questions) > 0:
                question_id = len(quiz.questions) + 1

        quiz.update_record()
        return redirect(url_for("edit_quiz", quiz_id=quiz_id))
    
    return render_base_template("_add-question.html", quiz_id=quiz_id, question_id=question_id, question=current_question, answer_type=answer_type)

@app.route("/delete_question/<int:quiz_id>/<int:question_id>", methods=["POST"])
def delete_question(quiz_id: int, question_id: int):
    quiz = Quiz.from_id(quiz_id)
    if not quiz:
        abort(404)
    user = get_session_user()
    if (quiz.owner_id != user.user_id):
        abort(403)
    list_of_questions = quiz.questions
    new_list_of_questions = [q for i, q in enumerate(list_of_questions, start=1) if i != question_id]
    quiz.questions = new_list_of_questions
    quiz.update_record()
    return redirect(url_for("edit_quiz", quiz_id=quiz_id))

def get_guest_user() -> User:
    u = User()
    u.user_id = 0
    u.name = "Guest"
    u.authority = AuthorityEnum.GUEST
    return u

def get_session_user()-> User:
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

    if quiz.visibility == VisibilityEnum.PRIVATE:
        user = get_session_user()
        if (user.user_id != quiz.owner_id):
            abort(404)
    owner = User.from_id(quiz.owner_id)
    return render_base_template("_view-quiz.html", quiz=quiz, owner=owner)
        
@app.route("/play-solo/<int:quiz_id>")
def play_solo(quiz_id):
    
    quiz = Quiz.from_id(quiz_id)
    if not quiz:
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
        questions=questions,
        user=get_session_user()
    )
