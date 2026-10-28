function toggleCorrectAnswer() {
    let questions = document.querySelectorAll('.fill-in-the-blank');
    let answers = document.querySelectorAll('.quiz-answer-text');

    questions.forEach(question => {
        // only toggles if question is response
        if (question.dataset.questionType.includes("Response")) {
            question.classList.toggle("hide");
        }
    });
    // only toggles if answer is correct
    answers.forEach(answer => {
        const correctness = JSON.parse(answer.dataset.isCorrect);
            if (correctness) {
                answer.classList.toggle("correct");
            }
    });
	
};