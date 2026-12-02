document.addEventListener('DOMContentLoaded', () => {
    const inputs = document.querySelectorAll('.h5p-input');
    const checkBtn = document.getElementById('check-btn');
    const retryBtn = document.getElementById('retry-btn');
    const solutionBtn = document.getElementById('solution-btn');
    const globalFeedback = document.getElementById('global-feedback');
    const scoreText = document.getElementById('score');
    const totalText = document.getElementById('total');
    const scoreFill = document.querySelector('.h5p-score-fill');

    // Correct answers configuration
    // We use arrays to allow multiple valid variations (e.g. single vs double quotes)
    const answers = {
        '1': ["'Spider-Man'", '"Spider-Man"'],
        '2': ["'ice cream'", '"ice cream"'],
        '3': [
            "[90, 92, 75, 100]",
            "[90,92,75,100]",
            "[90, 92, 75,100]",
            "[90,92, 75, 100]" // Add more variations if needed, or normalize spaces
        ]
    };

    function normalize(str) {
        return str.trim();
    }

    function checkAnswers() {
        let correctCount = 0;
        let totalCount = inputs.length;

        inputs.forEach(input => {
            const id = input.dataset.id;
            const userValue = normalize(input.value);
            const validAnswers = answers[id];

            // Special handling for array list to be more flexible with spaces
            let isCorrect = false;

            if (id === '3') {
                // Remove all spaces for comparison for the list challenge
                const userNoSpace = userValue.replace(/\s/g, '');
                const validNoSpace = validAnswers[0].replace(/\s/g, '');
                if (userNoSpace === validNoSpace) {
                    isCorrect = true;
                }
            } else {
                if (validAnswers.includes(userValue)) {
                    isCorrect = true;
                }
            }

            const feedbackEl = document.getElementById(`feedback-${id}`);

            if (isCorrect) {
                input.classList.add('correct');
                input.classList.remove('wrong');
                input.disabled = true;
                correctCount++;
                // feedbackEl.textContent = "Correct!";
                // feedbackEl.className = "feedback-inline correct";
            } else {
                input.classList.add('wrong');
                input.classList.remove('correct');
                input.disabled = true;
                // feedbackEl.textContent = "Incorrect";
                // feedbackEl.className = "feedback-inline wrong";
            }
        });

        // Update Score
        scoreText.textContent = correctCount;
        totalText.textContent = totalCount;
        const percentage = (correctCount / totalCount) * 100;
        scoreFill.style.width = `${percentage}%`;

        globalFeedback.classList.remove('hidden');
        checkBtn.classList.add('hidden');
        retryBtn.classList.remove('hidden');
        solutionBtn.classList.remove('hidden');
    }

    function retry() {
        inputs.forEach(input => {
            input.classList.remove('correct', 'wrong');
            input.disabled = false;
            input.value = '';
        });

        document.querySelectorAll('.feedback-inline').forEach(el => el.classList.add('hidden'));

        globalFeedback.classList.add('hidden');
        checkBtn.classList.remove('hidden');
        retryBtn.classList.add('hidden');
        solutionBtn.classList.add('hidden');
    }

    function showSolution() {
        inputs.forEach(input => {
            const id = input.dataset.id;
            const validAnswers = answers[id];

            // If it was wrong, show the correct answer
            if (input.classList.contains('wrong') || input.value === '') {
                input.value = validAnswers[0]; // Show the first preferred answer
                input.classList.remove('wrong');
                input.classList.add('correct'); // Or a different style for "solution shown"
            }
        });
        solutionBtn.classList.add('hidden');
    }

    checkBtn.addEventListener('click', checkAnswers);
    retryBtn.addEventListener('click', retry);
    solutionBtn.addEventListener('click', showSolution);
});
