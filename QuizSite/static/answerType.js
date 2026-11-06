function toggleAnswerContainer() {
	let type = document.getElementById('answer-type').value;
	let multipleChoiceContainer = document.getElementById('multiple-choice-answer-container');
	let trueFalseContainer = document.getElementById('true-false-answer-container');
	let fillInTheBlankContainer = document.getElementById('fill-in-the-blank-answer-container');
	
	function setContainerDisabled(container, enable) {
        if (!container) return;
        container.style.display = enable ? 'flex' : 'none';

        const inputs = container.querySelectorAll('textarea, select');
        inputs.forEach(input => {
            input.disabled = !enable;
        });
    }

	if (type === 'multiple-choice') {
		setContainerDisabled(multipleChoiceContainer, true);
		setContainerDisabled(trueFalseContainer, false);
		setContainerDisabled(fillInTheBlankContainer, false);
	}
	else if (type === 'true-false') {
		setContainerDisabled(trueFalseContainer, true);
		setContainerDisabled(multipleChoiceContainer, false);
		setContainerDisabled(fillInTheBlankContainer, false);
	} else if (type === 'fill-in-the-blank') {
		setContainerDisabled(fillInTheBlankContainer, true);
		setContainerDisabled(multipleChoiceContainer, false);
		setContainerDisabled(trueFalseContainer, false);
	}
};

function addMultipleChoiceAnswer(numOfAnswers) {
	let multipleChoiceContainer = document.getElementById('multiple-choice-answer-container');
	let newAnswer = document.createElement('div');
	let clickedButton = document.querySelector(`button[onclick="addMultipleChoiceAnswer(${numOfAnswers})"]`);
	let totalWrongAnswers = document.getElementById('multiple-choice-wrong-answer-total');

	// if the number of options is less than 4, allow add
	if (numOfAnswers < 4) {
		clickedButton.remove();

		totalWrongAnswers.value++;
		newAnswer.innerHTML = `
			<div style="display: flex; flex-direction: row; align-items: center;">
				<label for="wrong-answer" style="font-size: 1.5em; margin-right: 16px;">Wrong Answer:</label>
				<textarea id="wrong-answer" name="multiple-choice-wrong-answer${numOfAnswers}" style="resize: none; width: 80%; margin-right: auto; font-size: 1.5em;"></textarea>
				<button id="add-wrong-answer-button" type="button" onclick="addMultipleChoiceAnswer(${numOfAnswers + 1})" style="background-color: #FFD631; color: #ffffff; text-decoration: none; width:40px; height:40px; border-radius: 50%; border:none; font-size:2em; margin-right: auto;">+</button>
			</div>
		`;
		multipleChoiceContainer.appendChild(newAnswer);
	}
	else {
		alert('Maximum number of wrong answers reached.');
	}
}

function addFillInTheBlankAnswer(numOfKeywords) {
	let fillInTheBlankContainer = document.getElementById('fill-in-the-blank-answer-container');
	let newAnswer = document.createElement('div');
	let clickedButton = document.querySelector(`button[onclick="addFillInTheBlankAnswer(${numOfKeywords})"]`);
	let totalCorrectKeywords = document.getElementById('fill-in-the-blank-correct-keyword-total');
	// if the number of correct keywords printed out is less than 4
	if (numOfKeywords < 4) {
		clickedButton.remove();
		totalCorrectKeywords.value++;

		newAnswer.innerHTML = `
			<div style="display: flex; flex-direction: row; align-items: center;">
				<label for="fill-in-the-blank-answer${numOfKeywords + 1}" style="font-size: 1.5em; margin-right: 10px;">Correct Answer: </label>
                <textarea id="fill-in-the-blank-answer${numOfKeywords + 1}" name="fill_in_the_blank_answer${numOfKeywords + 1}" style="resize: none; width: 80%; margin-right: auto; font-size: 1.5em;"></textarea>
                <button type="button" onclick="addFillInTheBlankAnswer(${numOfKeywords + 1})" style="background-color: #FFD631; color: #ffffff; text-decoration: none; width:40px; height:40px; border-radius: 50%; border:none; font-size:2em; margin-right: auto;">+</button>
			</div>
		`;
		fillInTheBlankContainer.appendChild(newAnswer);
	}
	else {
		alert('Maximum number of correct answers reached.');
	}
}

document.addEventListener("DOMContentLoaded", function() {
    toggleAnswerContainer();
	
});