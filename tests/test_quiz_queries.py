import sys

from pathlib import Path
import unittest
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'QuizSite'))

from main import app
from database_functions import get_provider
from data_common import VisibilityEnum
from data_user import User
from data_quiz import Quiz


class QuizQueryTest(unittest.TestCase):
    def setUp(self):
        # Keep test data separate from the application's normal database.
        self.previous_config = {key: app.config.get(key) for key in ('TESTING', 'DATABASE')}
        self.temp = tempfile.TemporaryDirectory()
        app.config.update(
            TESTING=True,
            DATABASE=str(Path(self.temp.name) / 'test.sqlite'),
        )
        self.client = app.test_client()
        self.context = app.app_context()

        self.setup_testdata()
    def tearDown(self):
        for key, value in self.previous_config.items():
            if value is None:
                app.config.pop(key, None)
            else:
                app.config[key] = value
        self.temp.cleanup()
    def make_account(self, name) -> User:
        return User.new_user(name, 'example-password')
    def make_quiz(self, visibility : VisibilityEnum, owner : User):
        quiz = Quiz.new_quiz('dontcare', owner.user_id)
        quiz.visibility = visibility
        quiz.update_record()
        return quiz
    def setup_testdata(self):
        with self.context:
            self.user_nothing = self.make_account("OwnsNothing")
            self.user_owner1 = self.make_account("Owner1")
            self.user_owner2 = self.make_account("Owner2")

            self.quiz1_1 = self.make_quiz(VisibilityEnum.PUBLIC, self.user_owner1)
            self.quiz1_2 = self.make_quiz(VisibilityEnum.PRIVATE, self.user_owner1)
            self.quiz1_3 = self.make_quiz(VisibilityEnum.UNLISTED, self.user_owner1)

            self.quiz2_1 = self.make_quiz(VisibilityEnum.PUBLIC, self.user_owner2)

            self.user_owner3 = self.make_account("Owner3")
            self.quiz3_1 = self.make_quiz(VisibilityEnum.PUBLIC, self.user_owner3)
            self.quiz3_2 = self.make_quiz(VisibilityEnum.PUBLIC, self.user_owner3)
            self.quiz3_3 = self.make_quiz(VisibilityEnum.PUBLIC, self.user_owner3)
            self.quiz3_4 = self.make_quiz(VisibilityEnum.PUBLIC, self.user_owner3)
            self.quiz3_1.title = "nothing"
            self.quiz3_2.title = "Many dogs"
            self.quiz3_3.title = "I sell hotdogs"
            self.quiz3_4.title = "Dogs are real"
            self.quiz3_1.description = "but dogs"
            self.quiz3_1.update_record()
            self.quiz3_2.update_record()
            self.quiz3_3.update_record()
            self.quiz3_4.update_record()


    def test_search_excludes_private_and_unlisted_matches(self):
        with self.context:
            # Both title and description matches must respect visibility.
            self.quiz1_2.title = "secret dogs"
            self.quiz1_3.description = "secret dogs"
            self.quiz1_2.update_record()
            self.quiz1_3.update_record()
            rows = get_provider().filter_public_quizzes("dog")
            self.assertEqual(len(rows), 4)
            self.assertTrue(all(row['Visibility'] == VisibilityEnum.PUBLIC for row in rows))
            self.assertEqual(get_provider().filter_public_quizzes("' OR 1=1 --"), [])

    def test_no_owned_quizzes(self):
        with self.context:
            quizzes = get_provider().list_quizzes_by_owner(self.user_nothing.user_id)
            self.assertEqual(len(quizzes), 0)
    def test_three_owned_quizzes(self):
        with self.context:
            quizzes = get_provider().list_quizzes_by_owner(self.user_owner1.user_id)
            self.assertEqual(len(quizzes), 3)

            quizset = set([Quiz.from_data(quizdata).quiz_id for quizdata in quizzes]) #type: ignore
            compare_set = set([self.quiz1_1.quiz_id,self.quiz1_2.quiz_id,self.quiz1_3.quiz_id])

            self.assertEqual(quizset, compare_set)
    def test_one_owned_quiz(self):
        with self.context:
            quizzes = get_provider().list_quizzes_by_owner(self.user_owner2.user_id)
            self.assertEqual(len(quizzes), 1)

            self.assertEqual(Quiz.from_data(quizzes[0]).quiz_id, self.quiz2_1.quiz_id) #type: ignore
    def test_no_filtered_quizzes(self):
        with self.context:
            quizzes = get_provider().filter_public_quizzes("nil")

            self.assertEqual(len(quizzes),0)
    def test_one_filtered_quiz_exact(self):
        with self.context:
            quizzes = get_provider().filter_public_quizzes("nothing")

            self.assertEqual(len(quizzes),1)
            self.assertEqual(Quiz.from_data(quizzes[0]).quiz_id, self.quiz3_1.quiz_id) #type: ignore
    def test_one_filtered_quiz_end(self):
        with self.context:
            quizzes = get_provider().filter_public_quizzes("thing")

            self.assertEqual(len(quizzes),1)
            self.assertEqual(Quiz.from_data(quizzes[0]).quiz_id, self.quiz3_1.quiz_id) #type: ignore
    def test_four_filtered_quizzes(self):
        with self.context:
            quizzes = get_provider().filter_public_quizzes("dog")

            quizset = set([Quiz.from_data(quizdata).quiz_id for quizdata in quizzes]) #type: ignore
            compare_set = set([self.quiz3_1.quiz_id,self.quiz3_2.quiz_id,self.quiz3_3.quiz_id,self.quiz3_4.quiz_id])

            self.assertEqual(len(quizzes),4)
            self.assertEqual(quizset, compare_set)

if __name__ == '__main__':
    unittest.main()
