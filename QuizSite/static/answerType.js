function toggleAnswerContainer() {
	let type = document.getElementById('answer-type').value;
	let multipleChoiceContainer = document.getElementById('multiple-choice-answer-container');
	let trueFalseContainer = document.getElementById('true-false-answer-container');
	let fillInTheBlankContainer = document.getElementById('fill-in-the-blank-answer-container');
	
	if (type === 'multiple-choice') {
		multipleChoiceContainer.style.display = 'flex';
		trueFalseContainer.style.display = 'none';
		fillInTheBlankContainer.style.display = 'none';
	}
	else if (type === 'true-false') {
		trueFalseContainer.style.display = 'flex';
		multipleChoiceContainer.style.display = 'none';
		fillInTheBlankContainer.style.display = 'none';
	} else if (type === 'fill-in-the-blank') {
		fillInTheBlankContainer.style.display = 'flex';
		multipleChoiceContainer.style.display = 'none';
		trueFalseContainer.style.display = 'none';
	}
};

function addMultipleChoiceAnswer(numOfWrongAnswers) {
	let multipleChoiceContainer = document.getElementById('multiple-choice-answer-container');
	let newAnswer = document.createElement('div');
	let clickedButton = document.querySelector(`button[onclick="addMultipleChoiceAnswer(${numOfWrongAnswers})"]`);
	let totalWrongAnswers = document.getElementById('multiple-choice-wrong-answer-total');

	// if the number of wrong answers printed out is less than 3
	if (numOfWrongAnswers < 3) {
		clickedButton.remove();

		totalWrongAnswers.value++;
		newAnswer.innerHTML = `
			<div style="display: flex; flex-direction: row; align-items: center;">
				<label for="wrong-answer${numOfWrongAnswers + 1}" style="font-size: 1.5em; margin-right: 16px;">Wrong Answer:</label>
				<textarea id="wrong-answer${numOfWrongAnswers + 1}" name="multiple-choice-wrong-answer${numOfWrongAnswers + 1}" style="resize: none; width: 80%; margin-right: auto; font-size: 1.5em;"></textarea>
				<button id="add-wrong-answer-button" type="button" onclick="addMultipleChoiceAnswer(${numOfWrongAnswers + 1})" style="background-color: #FFD631; color: #ffffff; text-decoration: none; width:40px; height:40px; border-radius: 50%; border:none; font-size:2em; margin-right: auto;">+</button>
			</div>
		`;
		multipleChoiceContainer.appendChild(newAnswer);
	}
	else {
		alert('Maximum number of wrong answers reached.');
	}
}

function deleteMultipleChoiceAnswer(index) {
	// idea: find the input the button belongs to and delete the entire div holding it
	// find a way to update append of id for the inputs after the deleted div
	let input = document.getElementById(`wrong-answer${index}`);
	let totalWrongAnswers = document.getElementById('multiple-choice-wrong-answer-total');
	let thisContainer = input.closest('div');
	
	for (let i = index; i < totalWrongAnswers.value; i++) {
		let nextInput = document.getElementById(`wrong-answer${i + 1}`);
		if (nextInput) {
			nextInput.setAttribute('id', `wrong-answer${i}`);
			nextInput.setAttribute('name', `multiple-choice-wrong-answer${i}`);
			let label = nextInput.closest('label');
			label.setAttribute('for', `wrong-answer${i}`);
		}
	}
	thisContainer.remove();
	totalWrongAnswers.value--;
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