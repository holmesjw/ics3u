var scorm = {
    connection: null,
    init: function () {
        try { this.connection = this.findAPI(window); } catch (e) { this.connection = null; }
        if (this.connection) {
            this.connection.LMSInitialize("");
            console.log("SCORM API Found and Initialized");
        } else {
            console.warn("SCORM API Not Found - Running in standalone mode");
        }
    },
    findAPI: function (win) {
        var findAPITries = 0;
        while ((win.API == null) && (win.parent != null) && (win.parent != win)) {
            findAPITries++;
            if (findAPITries > 500) {
                console.error("Error finding API -- too deep.");
                return null;
            }
            win = win.parent;
        }
        return win.API;
    },
    setScore: function (score, max) {
        console.log("Reporting Score: " + score + "/" + max);
        if (this.connection) {
            this.connection.LMSSetValue("cmi.core.score.raw", score);
            this.connection.LMSSetValue("cmi.core.score.max", max);
            this.connection.LMSSetValue("cmi.core.score.min", 0);

            // For flashcards, maybe only pass if 100%? Or 80%? 
            // Usually Knowledge Checks are drill-and-practice.
            // Let's set 'passed' if they completed the deck (even if 0 score?), 
            // no, usually implies mastery. Let's stick to 100% for simple checks, 
            // or just 'completed' status.
            // Actually, let's just use 100% = passed, else failed/incomplete.
            if (score === max) {
                this.connection.LMSSetValue("cmi.core.lesson_status", "passed");
            } else {
                this.connection.LMSSetValue("cmi.core.lesson_status", "completed"); // Mark as completed regardless of score?
            }
            this.connection.LMSCommit("");
        }
    },
    finish: function () {
        if (this.connection) {
            this.connection.LMSFinish("");
        }
    }
};

const cardsData = [
    { q: 'my_list.append("new")', a: 'Adds "new" to the end of the list.' },
    { q: 'del my_list[0]', a: 'Deletes the item at index 0.' },
    { q: 'my_list.remove("apple")', a: 'Finds and removes the first item with the value "apple".' },
    { q: 'my_list.sort()', a: 'Sorts the list in place.' },
    { q: 'item = my_list.pop()', a: 'Removes and returns the LAST item.' }
];

document.addEventListener('DOMContentLoaded', function () {
    scorm.init();

    let currentIndex = 0;
    let score = 0;

    // UI Elements
    const cardEl = document.getElementById('flashcard');
    const qText = document.getElementById('card-question');
    const aText = document.getElementById('card-answer');
    const turnBtn = document.getElementById('turn-btn');
    const scoringBtns = document.getElementById('scoring-buttons');
    const wrongBtn = document.getElementById('wrong-btn');
    const rightBtn = document.getElementById('right-btn');

    const progressEl = document.querySelector('.progress-indicator');
    const curNum = document.getElementById('current-card-num');
    const totNum = document.getElementById('total-cards-num');

    const scene = document.querySelector('.flashcard-scene');
    const finalScreen = document.getElementById('final-screen');
    const finalScoreEl = document.getElementById('final-score');
    const retryBtn = document.getElementById('retry-btn');

    // Init
    totNum.textContent = cardsData.length;
    loadCard(0);

    function loadCard(index) {
        if (index >= cardsData.length) {
            showFinal();
            return;
        }

        // Reset state
        cardEl.classList.remove('flipped');
        turnBtn.style.display = 'inline-block';
        scoringBtns.style.display = 'none';

        // Set content
        qText.textContent = cardsData[index].q;
        aText.textContent = cardsData[index].a;
        curNum.textContent = index + 1;
    }

    turnBtn.addEventListener('click', function () {
        cardEl.classList.add('flipped');
        turnBtn.style.display = 'none';
        scoringBtns.style.display = 'block';
    });

    // Allow clicking card to flip too?
    cardEl.addEventListener('click', function () {
        // Toggle flip? Usually meant for "Review" mode, but here we enforce flow
        // so let's keep it rigorous: Button control only for scoring flow.
        // Or if not scored yet, allow flip to see answer.
        if (turnBtn.style.display !== 'none') {
            turnBtn.click();
        }
    });

    rightBtn.addEventListener('click', function () {
        score++;
        nextCard();
    });

    wrongBtn.addEventListener('click', function () {
        nextCard();
    });

    function nextCard() {
        currentIndex++;
        // Small delay to let user see feedback? 
        // Actually, immediate transition is efficient.
        // We need to wait for flip back? 
        // Better UX: Flip back then change content.

        cardEl.style.transition = 'none'; // Instant reset interaction
        cardEl.classList.remove('flipped');

        // Force reflow
        void cardEl.offsetWidth;

        cardEl.style.transition = 'transform 0.6s';
        loadCard(currentIndex);
    }

    function showFinal() {
        scene.style.display = 'none';
        progressEl.style.display = 'none';
        document.querySelector('.controls-area').style.display = 'none';
        finalScreen.style.display = 'block';

        finalScoreEl.textContent = `You scored ${score} out of ${cardsData.length}`;

        scorm.setScore(score, cardsData.length);
    }

    retryBtn.addEventListener('click', function () {
        currentIndex = 0;
        score = 0;
        scene.style.display = 'block';
        progressEl.style.display = 'block';
        document.querySelector('.controls-area').style.display = 'block';
        finalScreen.style.display = 'none';
        loadCard(0);
    });

    window.addEventListener('unload', function () {
        scorm.finish();
    });
});
