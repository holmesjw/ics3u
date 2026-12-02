document.addEventListener('DOMContentLoaded', () => {
    const questions = [
        {
            text: 'What is the value of avengers[2]?',
            options: ['Captain America', 'Thor', 'Hulk'],
            correctIndex: 1
        },
        {
            text: 'Which expression would you use to get the first item, "Iron Man"?',
            options: ['avengers[1]', 'avengers[0]', 'avengers.first()'],
            correctIndex: 1
        },
        {
            text: 'What is the value of avengers[-1]?',
            options: ['Iron Man', 'Black Widow', 'Error'],
            correctIndex: 1
        },
        {
            text: 'What is the value of avengers[-3]?',
            options: ['Captain America', 'Thor', 'Hulk'],
            correctIndex: 1
        }
    ];

    let currentQuestionIndex = 0;
    let score = 0;
    let selectedOptionIndex = -1;

    // UI Elements
    const questionText = document.getElementById('question-text');
    const optionsContainer = document.getElementById('options-container');
    const checkBtn = document.getElementById('check-btn');
    const nextBtn = document.getElementById('next-btn');
    const finishBtn = document.getElementById('finish-btn');
    const feedbackContainer = document.getElementById('feedback-container');
    const feedbackText = document.getElementById('feedback-text');
    const currentQuestionNum = document.getElementById('current-question-num');
    const totalQuestionsNum = document.getElementById('total-questions-num');
    const resultsScreen = document.getElementById('results-screen');
    const questionContainer = document.getElementById('question-container');
    const finalScoreSpan = document.getElementById('final-score');
    const finalTotalSpan = document.getElementById('final-total');
    const retryBtn = document.getElementById('retry-btn');
    const contextBox = document.querySelector('.h5p-context-box');
    const h5pFooter = document.querySelector('.h5p-footer');

    totalQuestionsNum.textContent = questions.length;

    function loadQuestion(index) {
        const q = questions[index];
        questionText.textContent = q.text;
        currentQuestionNum.textContent = index + 1;
        optionsContainer.innerHTML = '';
        selectedOptionIndex = -1;

        // Reset UI states
        checkBtn.classList.remove('hidden');
        checkBtn.disabled = true;
        nextBtn.classList.add('hidden');
        finishBtn.classList.add('hidden');
        feedbackContainer.classList.add('hidden');
        feedbackContainer.classList.remove('correct', 'wrong');

        q.options.forEach((opt, i) => {
            const btn = document.createElement('button');
            btn.textContent = opt;
            btn.classList.add('option-btn');
            btn.addEventListener('click', () => selectOption(i, btn));
            optionsContainer.appendChild(btn);
        });
    }

    function selectOption(index, btnElement) {
        if (checkBtn.classList.contains('hidden')) return; // Already checked

        // Deselect others
        const allOpts = optionsContainer.querySelectorAll('.option-btn');
        allOpts.forEach(b => b.classList.remove('selected'));

        // Select this one
        btnElement.classList.add('selected');
        selectedOptionIndex = index;
        checkBtn.disabled = false;
    }

    function checkAnswer() {
        const q = questions[currentQuestionIndex];
        const allOpts = optionsContainer.querySelectorAll('.option-btn');
        const selectedBtn = allOpts[selectedOptionIndex];

        // Disable all options
        allOpts.forEach(b => b.disabled = true);

        if (selectedOptionIndex === q.correctIndex) {
            // Correct
            score++;
            selectedBtn.classList.add('correct');
            feedbackContainer.classList.add('correct');
            feedbackText.textContent = "Correct!";
        } else {
            // Incorrect
            selectedBtn.classList.add('wrong');
            // Highlight correct one
            allOpts[q.correctIndex].classList.add('correct');
            feedbackContainer.classList.add('wrong');
            feedbackText.textContent = "Incorrect.";
        }

        feedbackContainer.classList.remove('hidden');
        checkBtn.classList.add('hidden');

        if (currentQuestionIndex < questions.length - 1) {
            nextBtn.classList.remove('hidden');
        } else {
            finishBtn.classList.remove('hidden');
        }
    }

    function showResults() {
        questionContainer.classList.add('hidden');
        contextBox.classList.add('hidden');
        h5pFooter.classList.add('hidden');
        resultsScreen.classList.remove('hidden');

        finalScoreSpan.textContent = score;
        finalTotalSpan.textContent = questions.length;
    }

    function resetQuiz() {
        currentQuestionIndex = 0;
        score = 0;
        resultsScreen.classList.add('hidden');
        questionContainer.classList.remove('hidden');
        contextBox.classList.remove('hidden');
        h5pFooter.classList.remove('hidden');
        loadQuestion(0);
    }

    checkBtn.addEventListener('click', checkAnswer);

    nextBtn.addEventListener('click', () => {
        currentQuestionIndex++;
        loadQuestion(currentQuestionIndex);
    });

    finishBtn.addEventListener('click', showResults);

    retryBtn.addEventListener('click', resetQuiz);

    // Init
    loadQuestion(0);
});
