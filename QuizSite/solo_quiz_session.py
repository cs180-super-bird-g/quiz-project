# import uuid
# from data_quiz import Quiz

# class QuizSession:

#     def __init__(self, quiz_id, question_limit=None):
#         self.session_id = str(uuid.uuid4())

#         self.quiz = Quiz.from_id(quiz_id)

#         if self.quiz is None:
#             raise ValueError("Quiz not found")

#         self.questions = self.quiz.get_randomized_questions(
#             limit=question_limit
#         )

#         self.current_index = 0
#         self.answers = []
#         self.completed = False

#     def get_current_question(self):

#         if self.current_index >= len(self.questions):
#             self.completed = True
#             return None

#         question = self.questions[self.current_index]

#         return question

#     def submit_answer(self, answer):

#         if self.completed:   
#             raise ValueError("Quiz already completed")

#         self.answers.append(answer)
#         self.current_index += 1

#         if self.current_index >= len(self.questions):
#             self.completed = True

#         return self.completed