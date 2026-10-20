from data_common import *

class ChoiceOption:
    """Represents an option for a ChoiceQuestion"""
    text : str
    """text: The title/text of the option"""
    is_correct : bool
    """is_correct: If the option is a/the correct answer"""
    def __init__(self):
        self.text = ""
        self.is_correct = False

class Question():
    text : str
    """text: The question's question text (i.e. the 'question')"""
    keyword : str
    """keyword: The keyword used for the question's question type in the database storage"""
    def __init__(self):
        self.keyword = "_invalid_"
        self.text = ""
    @staticmethod
    def from_json(question_json : str) -> 'Question':
        """Parses a json serialization of the question into a new Question object.
           If the JSON is invalid, will throw an exception."""
        return Question()
    def to_json(self) -> str:
        """Returns a json serialization of the question.""" 
        return ""
    @staticmethod
    def get_question_type_list() -> list:
        """Returns list of the question subclasses"""
        return [ChoiceQuestion, ResponseQuestion]


class ChoiceQuestion(Question):
    """A question with multiple choice answers"""
    options : list[ChoiceOption]
    """options: The list of options for the question"""
    def __init__(self):
        super().__init__()
        self.keyword = "choice"
        self.options = []
    @staticmethod
    def from_json(question_json : str) -> 'ChoiceQuestion':
        return ChoiceQuestion()
    def to_json(self) -> str:
        return ""

class ResponseQuestion(Question):
    """A question that accepts a free response input and compares it against a number of possible answers"""
    answers : list[str]
    """answers: The list of correct possible answers.
       Each string is a regex expression used to compare against a free response input.
       If any answer matches, the answer is correct."""
    def __init__(self):
        super().__init__()
        self.keyword = "response"
        self.answers = []
    @staticmethod
    def from_json(question_json : str) -> 'ResponseQuestion':
        return ResponseQuestion()
    def to_json(self) -> str:
        return ""
