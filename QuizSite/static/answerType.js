let wrongAnswerCount = 2;
let keywordCount = 2;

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

function addMultipleChoiceAnswer() {
	let multipleChoiceContainer = document.getElementById('multiple-choice-answer-container');
	let newAnswer = document.createElement('div');
	let clickedButton = document.querySelector('button[onclick="addMultipleChoiceAnswer()"]');

	if (wrongAnswerCount < 4) {
		clickedButton.remove();
		newAnswer.innerHTML = `
			<div style="display: flex; flex-direction: row; align-items: center;">
				<label for="wrong-answer1" style="font-size: 1.5em; margin-right: 16px;">Wrong Answer:</label>
				<textarea id="wrong-answer1" name="multiple-choice-wrong-answer1" style="resize: none; width: 80%; margin-right: auto; font-size: 1.5em;" required></textarea>
				<button id="add-wrong-answer-button" type="button" onclick="addMultipleChoiceAnswer()" style="background-color: #FFD631; color: #ffffff; text-decoration: none; width:40px; height:40px; border-radius: 50%; border:none; font-size:2em; margin-right: auto;">+</button>
			</div>
		`;
		multipleChoiceContainer.appendChild(newAnswer);
		wrongAnswerCount++;
	}
	else {
		alert('Maximum number of wrong answers reached.');
	}
}

function addFillInTheBlankAnswer() {
	let fillInTheBlankContainer = document.getElementById('fill-in-the-blank-answer-container');
	let newAnswer = document.createElement('div');
	let clickedButton = document.querySelector('button[onclick="addFillInTheBlankAnswer()"]');
	if (keywordCount < 4) {
		clickedButton.remove();
		newAnswer.innerHTML = `
			<div style="display: flex; flex-direction: row; align-items: center;">
				<label for="fill-in-the-blank-answer1" style="font-size: 1.5em; margin-right: 10px;">Correct Answer: </label>
                <textarea id="fill-in-the-blank-answer1" name="fill_in_the_blank_answer1" style="resize: none; width: 80%; margin-right: auto; font-size: 1.5em;" required></textarea>
                <button type="button" onclick="addFillInTheBlankAnswer()" style="background-color: #FFD631; color: #ffffff; text-decoration: none; width:40px; height:40px; border-radius: 50%; border:none; font-size:2em; margin-right: auto;">+</button>
			</div>
		`;
		fillInTheBlankContainer.appendChild(newAnswer);
		keywordCount++;
	}
	else {
		alert('Maximum number of correct answers reached.');
	}
}