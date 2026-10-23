import sys
sys.path.append("../") 
from database import *
from time import time

def get_test_data_user1() -> User:
    user = User()

    user.user_id = 1
    user.name = "Tester"
    user.time_created = int(time())
    user.settings = {}
    user.authority = AuthorityEnum.USER

    return user

def get_test_data_quiz1() -> Quiz:
    quiz = Quiz()
    quiz.quiz_id = 1
    quiz.title = "Test Quiz 1"
    quiz.owner_id = 1
    quiz.time_created = int(time())
    quiz.time_updated = quiz.time_created
    quiz.visibility = VisibilityEnum.PUBLIC
    quiz.views = 67
    quiz.practice_plays = 3

    question1 = ChoiceQuestion()
    question1.text = "What is 2 + 2?"
    option1 = ChoiceOption()
    option1.text = "4"
    option1.is_correct = True
    option2 = ChoiceOption()
    option2.text = "5"
    option2.is_correct = False
    option3 = ChoiceOption()
    option3.text = "Dog"
    option3.is_correct = False
    question1.options.append(option1)
    question1.options.append(option2)
    question1.options.append(option3)

    quiz.questions.append(question1)

    question2 = ChoiceQuestion()
    question2.text = "True or False: Birds can fly"
    option1 = ChoiceOption()
    option1.text = "True"
    option1.is_correct = True
    option2 = ChoiceOption()
    option2.text = "False"
    option2.is_correct = False
    question2.options.append(option1)
    question2.options.append(option2)

    quiz.questions.append(question2)

    question3 = ResponseQuestion()
    question3.text = "What do you call the device used to type letters and symbols on a computer?"
    question3.answers.append("(a\\s)?keyboard")

    quiz.questions.append(question3)

    return quiz
