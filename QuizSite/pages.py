# File containing routes to visible pages and similar stuff.
# Can be split into multiple files but importing this file should also load all
# subfiles.
from init import *
from database import Quiz
from database import User
from testdir import test_data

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
    quiz = session.get("question", [])
    return render_template("_create-quiz.html", quiz=quiz)

@app.route("/add_new_question", methods=["GET", "POST"])
@app.route("/add_new_question/<int:question_id>", methods=["GET", "POST"])
def add_question(question_id: int = None):
    list_of_questions = session.get("question", [])
    if question_id is not None and 0 <= question_id < len(list_of_questions):
        current_question = list_of_questions[question_id]
    else:
        current_question = None

    if request.method == "POST":
        question_text = request.form.get("question_text")
        answer_type = request.form.get("answer_type")

        new_question = {
            "question_text": question_text,
            "answer_type": answer_type,
            "mc_correct_answer": None,
            "tf_correct_answer": None,
            "fib_correct_answer": [],
            "mc_wrong_answer": [],
            "tf_wrong_answer": None,
        }

        if answer_type == "multiple-choice":
            correct_answer = request.form.get("multiple-choice-correct-answer")
            total_wrong_answers = int(request.form.get("multiple-choice-wrong-answer-total"))
            wrong_answer = [request.form.get(f"multiple-choice-wrong-answer{i}") for i in range(1, total_wrong_answers + 1)]
            new_question["mc_correct_answer"] = correct_answer
            new_question["mc_wrong_answer"] = wrong_answer
        elif answer_type == "true-false":
            if request.form.get("true_false_answer") == "true":
                correct_answer = "true"
                wrong_answer = ["false"]
            else:
                correct_answer = "false"
                wrong_answer = ["true"]
            new_question["tf_correct_answer"] = correct_answer
            new_question["tf_wrong_answer"] = wrong_answer
        elif answer_type == "fill-in-the-blank":
            total_correct_keywords = int(request.form.get("fill-in-the-blank-correct-keyword-total"))
            correct_answer = [request.form.get(f"fill_in_the_blank_answer{i}") for i in range(1, total_correct_keywords + 1)]
            new_question["fib_correct_answer"] = correct_answer

        # some logic to save new question to quiz 
        # from edit
        list_of_questions = session.get("question", [])
        if question_id is not None and 0 <= question_id < len(list_of_questions):
            list_of_questions[question_id] = new_question
        # from add
        else:
            list_of_questions.append(new_question)
        session["question"] = list_of_questions

        return redirect(url_for("create_quiz"))
    
    return render_template("_add-question.html", question_id=question_id, question=current_question)

@app.route("/delete_question/<int:question_id>", methods=["POST"])
def delete_question(question_id: int):
    list_of_questions = session.get("question", [])
    new_list_of_questions = [q for i, q in enumerate(list_of_questions, start=1) if i != question_id]
    session["question"] = new_list_of_questions
    return redirect(url_for("create_quiz"))

# not an actual usable function
def get_session_user()-> User:
    user = User()

    user.user_id = 1
    user.name = "Mock"
    user.time_created = int()
    user.settings = {}
    user.authority = 1

    return user

@app.route("/view_quiz/<quiz_id>")
def view_quiz(quiz_id : int):
    # this like doesn't work for now
    quiz = Quiz.from_id(quiz_id)
    if quiz is None:
        abort(404)
    user = get_session_user()
    owner = User.from_id(quiz.owner_id)
    return render_template("_view-quiz.html", quiz=quiz, owner=owner, user=user)

