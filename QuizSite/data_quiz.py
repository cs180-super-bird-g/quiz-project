import json
from data_common import *
from data_question import *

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
        return Quiz()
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
            questions.append(json.loads(question.to_json()))
        d['questions'] = questions
        return json.dumps(d)
    def update_record(self):
        """Updates the database record of the Quiz entry with the calling object's data.
           Automatically updates the time_updated attribute."""
        pass
