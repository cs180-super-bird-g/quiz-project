# from flask import Flask, render_template, abort, redirect, url_for
# import sqlite3

# app = Flask(__name__)

# def get_questions():
#     conn = sqlite3.connect('quiz.db')
#     cursor = conn.cursor()
#     cursor.execute("SELECT * FROM questions")
#     questions = cursor.fetchall()
#     conn.close()
#     return questions

# @app.route('/play_solo')
# def play_solo():
#     questions = get_questions()
#     return render_template('play_solo.html', questions=questions)
 
# if __name__ == '__main__':
#     app.run(debug=True)