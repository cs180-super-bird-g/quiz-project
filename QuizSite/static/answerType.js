let wrongAnswerCount = 1;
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
		newAnswer.innerHTML = `
			<div style="display: flex; flex-direction: row;">
				<label for="wrong-answer${wrongAnswerCount}">Wrong Answer:</label>
				<input type="text" id="wrong-answer${wrongAnswerCount}" name="multiple-choice-wrong-answer${wrongAnswerCount}">
			</div>
		`;
		multipleChoiceContainer.insertBefore(newAnswer, clickedButton);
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
		newAnswer.innerHTML = `
			<div style="display: flex; flex-direction: row;">
				<label for="fill-in-the-blank-answer${keywordCount}">Correct Answer:</label>
				<input type="text" id="fill-in-the-blank-answer${keywordCount}" name="fill_in_the_blank_answer${keywordCount}">
			</div>
		`;
		fillInTheBlankContainer.insertBefore(newAnswer, clickedButton);
		keywordCount++;
	}
	else {
		alert('Maximum number of correct answers reached.');
	}
}