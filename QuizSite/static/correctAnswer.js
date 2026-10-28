function toggleCorrectAnswer() {
	let answers = document.querySelectorAll('.quiz-answer-text');

    // if (correctness) {
    //     answer.classList.toggle("blank");
    // }

    answers.forEach(answer => {
        const correctness = JSON.parse(answer.dataset.isCorrect);
            if (correctness) {
                answer.classList.toggle("correct");
            }
    });
	
};

{/* <button id="correct-answer-toggle" class="buttonPadding" onclick="toggleCorrectAnswer()"></button>

<p id="quiz-answer-text" data-isCorrect='{{option.is_correct | tojson}}'>{{loop.index}}. {{option.text}} </p> 

<button id="correct-answer-toggle" class="buttonPadding"></button>*/}