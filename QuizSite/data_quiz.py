from time import time
import json
from data_common import *
from data_question import *
import database_functions as db

class Quiz():
    quiz_id : int
    """quiz_id: Unique ID of the quiz
       0 will be used a stand-in for 'invalid quiz'/'no quiz' and should not be used."""
    title : str
    """title: The display name of the quiz"""
    description : str
    """description: Description of the quiz provided by the creator.
       TO-CONSIDER: Allow to be HTML/Markdown?"""
    owner_id : int
    """owner_id: The ID of the user that created and owns the quiz"""
    time_created : int
    """time_created: Timestamp of when the quiz was created.
       The value is a number as returned by time.time()"""
    time_updated : int
    """time_updated: Timestamp updated when information of the quiz is updated.
       The value is a number as returned by time.time()"""
    visibility : VisibilityEnum
    """visibility: The visibility setting of the quiz.
       VisibilityEnum.PRIVATE  : Can only be accessed by the owner.
       VisibilityEnum.UNLISTED : Can be accessed by anyone via link but will not appear indexed in searches.
       VisibilityEnum.PUBLIC   : Can be accsesed by anyone and appears indexed in searches."""
    views : int
    """views: A view count that is updated each time that the quiz is viewed.
       This should be when:
        - The quiz info page is accessed
        - A 'join game' link for a QuizGame of the Quiz is accessed """
    practice_plays : int
    """practice_plays: A play count that is updated each time somebody runs a QuizPractice for this quiz."""
    questions : list[Question]
    """questions: The list of questions for the quiz"""
    def __init__(self):
        self.quiz_id = 0
        self.title = "_invalid_"
        self.description = ""
        self.owner_id = 0
        self.time_created = 0
        self.time_updated = 0
        self.visibility = VisibilityEnum.PRIVATE
        self.views = 0
        self.practice_plays = 0
        self.questions = []
    @staticmethod
    def from_id(quiz_id : int) -> 'Quiz | None':
        """Returns the Quiz entry with the given id, or none if none is found"""
        try:
            data = db.provider.get_quiz_data(quiz_id)
            return Quiz.from_data(data)
        except ValueError:
            return None

    @staticmethod
    def list_public() -> list['Quiz']:
        """Return public quizzes as model instances."""
        return [
            Quiz.from_data(data)
            for data in db.provider.list_public_quizzes()
        ]

    @staticmethod
    def list_by_owner(owner_id: int) -> list['Quiz']:
        return [Quiz.from_data(data) for data in db.provider.list_quizzes_by_owner(owner_id)]

    @staticmethod
    def search_public(query: str) -> list['Quiz']:
        return [Quiz.from_data(data) for data in db.provider.filter_public_quizzes(query)]

    @staticmethod
    def from_data(data : dict) -> 'Quiz':
        quiz = Quiz()
        quiz.quiz_id = data['QuizId']
        quiz.title = data['Title']
        quiz.description = data['Description']
        quiz.owner_id = data['OwnerId']
        quiz.time_created = data['TimeCreated']
        quiz.time_updated = data['TimeUpdated']
        quiz.visibility = data['Visibility']
        quiz.views = data['Views']
        quiz.practice_plays = data['PracticePlays']
        quiz.load_quizdata(data['QuizData'])
        return quiz

    @staticmethod
    def from_json(quiz_json : str) -> 'Quiz':
        """Parses a json serialization of the quiz into a new Quiz object.
           If the JSON is invalid, will throw an exception."""
        d = json.loads(quiz_json)
        quiz = Quiz()
        quiz.quiz_id = d['quiz_id']
        quiz.title = d['title']
        quiz.description = d['description']
        quiz.owner_id = d['owner_id']
        quiz.time_created = d['time_created']
        quiz.time_updated = d['time_updated']
        quiz.visibility = VisibilityEnum(d['visibility'])
        quiz.views = d['views']
        quiz.practice_plays = d['practice_plays']
        quiz.questions = []
        for question in d['questions']:
            quiz.questions.append(Question.from_json(json.dumps(question)))
        return quiz
    @staticmethod
    def new_quiz(title : str, owner_id : int) -> 'Quiz':
        """Creates a new blank quiz with the given title owned by the given user ID.
        Returns ValueError if the given owner is invalid
        Returns ValueError if the title is invalid."""
        # checks
        try:
            db.provider.get_user_data(owner_id)
        except ValueError:
            raise ValueError

        if not (Quiz.is_title_valid(title)):
            raise ValueError

        q = Quiz()
        q.title = title
        q.owner_id = owner_id
        q.time_created = int(time())
        q.time_updated = q.time_created

        data = {}
        data['Title'] = q.title
        data['Description'] = q.description
        data['OwnerId'] = q.owner_id
        data['TimeCreated'] = q.time_created
        data['TimeUpdated'] = q.time_updated
        data['Visibility'] = int(q.visibility)
        data['Views'] = q.views
        data['PracticePlays'] = q.practice_plays

        data['QuizData'] = json.dumps(q.get_quizdata())

        q.quiz_id = db.provider.new_quiz_data(data)
        return q
    @staticmethod
    def is_title_valid(title : str) -> bool:
        """Validates that the given title is valid for a Quiz"""
        # TODO: Do
        return True
    @staticmethod
    def is_description_valid(description : str) -> bool:
        """Validates that the given description is valid for a Quiz"""
        # TODO: Do
        return True
    @staticmethod
    def sort_search_results(results : 'list[Quiz]', query : str) -> 'list[Quiz]':
        """Given a list of search results and a string query, returns a list of
        the results sorted by relevance."""
        # TODO: Do
        return results
    def load_quizdata(self, data : dict):
        """Parses the QuizData dict and fills in appropriate values.
           Used to retrieve question data from the DB"""
        self.questions = []
        questions = data['questions']
        for question in questions:
            self.questions.append(Question.from_json(json.dumps(question)))
    def get_quizdata(self) -> dict:
        """Returns the QuizData dict used to store quiz configuration in the DB. """
        data = {}
        data['questions'] = []
        for question in self.questions:
            data['questions'].append(question.to_dict())

        return data
    def to_json(self) -> str:
        """Returns a json serialization of the quiz."""
        d = {}
        d['quiz_id'] = self.quiz_id
        d['title'] = self.title
        d['description'] = self.description
        d['owner_id'] = self.owner_id
        d['time_created'] = self.time_created
        d['time_updated'] = self.time_updated
        d['visibility'] = int(self.visibility)
        d['views'] = self.views
        d['practice_plays'] = self.practice_plays
        questions = []
        for question in self.questions:
            questions.append(question.to_dict())
        d['questions'] = questions
        return json.dumps(d)
    def add_view(self):
        """Updates the Quiz to have one more view."""
        self.views += 1

        db.provider.increment_quiz_views(self.quiz_id)
    def add_practice_play(self):
        """Updates the Quiz to have one more practice play."""
        self.practice_plays += 1

        db.provider.increment_quiz_practice_plays(self.quiz_id)

    def delete(self):
        """Delete this quiz and its associated provider-managed data."""
        db.provider.delete_quiz(self.quiz_id)

    def update_record(self):
        """Updates the database record of the Quiz entry with the calling object's data.
           Automatically updates the time_updated attribute."""
        # set time
        self.time_updated = int(time())
        # update record
        d = {}
        d['Title'] = self.title
        d['Description'] = self.description
        d['OwnerId'] = self.owner_id
        d['TimeCreated'] = self.time_created
        d['TimeUpdated'] = self.time_updated
        d['Visibility'] = self.visibility
        d['Views'] = self.views
        d['PracticePlays'] = self.practice_plays

        d['QuizData'] = json.dumps(self.get_quizdata())

        db.provider.update_quiz_data(self.quiz_id, d)
        