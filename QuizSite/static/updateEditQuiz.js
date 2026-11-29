document.getElementById('quiz-title').addEventListener('change', function() {
    document.getElementById('quiz-title').submit();
});

document.getElementById('quiz-description').addEventListener('change', function() {
    document.getElementById('quiz-description').submit();
});

function openPublishBox() {
    document.getElementById('publish-box').style.display = 'flex';
}

function closePublishBox() {
    document.getElementById('publish-box').style.display = 'none';
}