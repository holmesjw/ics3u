document.addEventListener('DOMContentLoaded', () => {
    const codeLines = [
        { text: '# A few different variables are defined below.', isCorrect: false, isComment: true },
        { text: '', isCorrect: false },
        { text: 'favourite_movies = ["The Matrix", "Dune"]', isCorrect: true },
        { text: 'animal = "python"', isCorrect: false },
        { text: 'user_info = ("Logan", 140185323)', isCorrect: false },
        { text: 'high_scores = [1050, 980, 875]', isCorrect: true },
        { text: 'empty_shopping_list = []', isCorrect: true }
    ];

    const container = document.getElementById('code-container');
    const checkBtn = document.getElementById('check-btn');
    const retryBtn = document.getElementById('retry-btn');
    const feedback = document.getElementById('feedback');
    const scoreText = document.getElementById('score');
    const totalText = document.getElementById('total');
    const scoreFill = document.querySelector('.h5p-score-fill');

    let isChecked = false;

    function init() {
        container.innerHTML = '';
        isChecked = false;
        feedback.classList.add('hidden');
        retryBtn.classList.add('hidden');
        checkBtn.classList.remove('hidden');

        codeLines.forEach((line, index) => {
            const div = document.createElement('div');
            div.textContent = line.text;
            div.classList.add('code-line');
            div.dataset.index = index;

            // Don't make empty lines or comments clickable/interactive in the same way?
            // H5P usually makes everything clickable. Let's stick to that for simplicity, 
            // but maybe style comments differently if needed. 
            // For now, everything is clickable except empty lines which are hard to click.
            if (line.text.trim() === '') {
                div.style.pointerEvents = 'none';
            }

            div.addEventListener('click', () => {
                if (isChecked) return;
                div.classList.toggle('selected');
            });

            container.appendChild(div);
        });
    }

    checkBtn.addEventListener('click', () => {
        isChecked = true;
        let score = 0;
        const totalCorrect = codeLines.filter(l => l.isCorrect).length;

        const uiLines = container.querySelectorAll('.code-line');

        uiLines.forEach((div, index) => {
            const data = codeLines[index];
            const isSelected = div.classList.contains('selected');

            if (isSelected && data.isCorrect) {
                div.classList.add('correct-answer');
                score++;
            } else if (isSelected && !data.isCorrect) {
                div.classList.add('wrong-answer');
                score--; // Penalty for wrong answers? H5P usually does this.
            } else if (!isSelected && data.isCorrect) {
                div.classList.add('missed-answer');
            }
        });

        // H5P scoring: usually (correct - wrong) / total_correct, clamped at 0
        // Let's do simple correct count for now, or the H5P standard.
        // Let's stick to simple: Correct Selections / Total Correct Options.
        // If we penalize, it might be discouraging.
        // Let's just count correct selections for the display, but H5P usually penalizes.
        // Let's do: Score = Max(0, Correctly Selected - Incorrectly Selected)

        let calculatedScore = 0;
        uiLines.forEach((div, index) => {
            const data = codeLines[index];
            const isSelected = div.classList.contains('selected');
            if (isSelected) {
                if (data.isCorrect) calculatedScore++;
                else calculatedScore--;
            }
        });

        calculatedScore = Math.max(0, calculatedScore);

        scoreText.textContent = calculatedScore;
        totalText.textContent = totalCorrect;

        const percentage = (calculatedScore / totalCorrect) * 100;
        scoreFill.style.width = `${percentage}%`;

        feedback.classList.remove('hidden');
        checkBtn.classList.add('hidden');
        retryBtn.classList.remove('hidden');
    });

    retryBtn.addEventListener('click', init);

    init();
});
