import json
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
    @staticmethod
    def from_dict(option_dict : dict) -> 'ChoiceOption':
        option = ChoiceOption()
        option.text = option_dict['text']
        option.is_correct = option_dict['is_correct']
        return option
    def to_dict(self) -> dict:
        return {"text":self.text,"is_correct":self.is_correct}

class Question():
    text : str
    """text: The question's question text (i.e. the 'question')"""
    keyword : str
    """keyword: The keyword used for the question's question type in the database storage"""
    def __init__(self):
        self.keyword = self.get_keyword()
        self.text = ""
    @staticmethod
    def get_keyword() -> str:
        return "_invalid_"
    @staticmethod
    def from_json(question_json : str) -> 'Question':
        """Parses a json serialization of the question into a new Question object.
           If the JSON is invalid, will throw an exception."""
        # TODO/NOTE: To avoid changing the interface currently converting between json/string an unneeded number of times
        #            Ideally refactor at some point
        d = json.loads(question_json)
        for question_type in Question.get_question_type_list():
            if question_type.get_keyword() == d['keyword']:
                return question_type.from_json(question_json)

        question = Question()
        question.text = d['text']
        question.keyword = d['keyword']
        return question
    def to_json(self) -> str:
        """Returns a json serialization of the question.""" 
        d = {}
        d['text'] = self.text
        d['keyword'] = self.keyword
        return json.dumps(d)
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
        self.keyword = self.get_keyword()
        self.options = []
    @staticmethod
    def get_keyword() -> str:
        return "choice"
    @staticmethod
    def from_json(question_json : str) -> 'ChoiceQuestion':
        question = ChoiceQuestion()
        d = json.loads(question_json)
        question.text = d['text']
        question.keyword = d['keyword']
        question.options = []
        for option in d['options']:
            question.options.append(ChoiceOption.from_dict(option))
        return question
    def to_json(self) -> str:
        d = {}
        d['text'] = self.text
        d['keyword'] = self.keyword
        options = []
        for option in self.options:
            options.append(option.to_dict())
        d['options'] = options
        return json.dumps(d)

class ResponseQuestion(Question):
    """A question that accepts a free response input and compares it against a number of possible answers"""
    answers : list[str]
    """answers: The list of correct possible answers.
       Each string is a regex expression used to compare against a free response input.
       If any answer matches, the answer is correct."""
    def __init__(self):
        super().__init__()
        self.keyword = self.get_keyword()
        self.answers = []
    @staticmethod
    def get_keyword() -> str:
        return "response"
    @staticmethod
    def from_json(question_json : str) -> 'ResponseQuestion':
        question = ResponseQuestion()
        d = json.loads(question_json)
        question.text = d['text']
        question.keyword = d['keyword']
        question.answers = d['answers']
        return question
    def to_json(self) -> str:
        d = {}
        d['text'] = self.text
        d['keyword'] = self.keyword
        d['answers'] = self.answers
        return json.dumps(d)
