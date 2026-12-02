// SCORM Hello World / Wrapper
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
        // Look for SCORM 1.2 API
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
    setScore: function (score, max, min) {
        if (this.connection) {
            this.connection.LMSSetValue("cmi.core.score.raw", score);
            this.connection.LMSSetValue("cmi.core.score.max", max);
            this.connection.LMSSetValue("cmi.core.score.min", min);

            // Set status
            var status = (score >= max) ? "passed" : "incomplete";
            // If they got some points but not all, maybe failed? Or just completed? 
            // For simple drill, usually passed if 100%, otherwise incomplete/failed.
            // Let's stick to passed/failed for 100% correctness.
            if (score === max) {
                this.connection.LMSSetValue("cmi.core.lesson_status", "passed");
            } else {
                this.connection.LMSSetValue("cmi.core.lesson_status", "failed");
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

document.addEventListener('DOMContentLoaded', function () {
    scorm.init();

    const blanks = document.querySelectorAll('.h5p-blank');
    const checkBtn = document.getElementById('check-btn');
    const retryBtn = document.getElementById('retry-btn');
    const feedback = document.getElementById('feedback');

    checkBtn.addEventListener('click', function () {
        let correctCount = 0;
        let total = blanks.length;

        blanks.forEach(input => {
            const userAnswer = input.value.trim();
            const correctAnswer = input.getAttribute('data-answer');

            // Simple validation (case-sensitive as Python keywords are)
            // But usually H5P ignores surrounding whitespace, handled by trim()
            if (userAnswer === correctAnswer) {
                correctCount++;
                input.classList.add('correct');
                input.classList.remove('incorrect');
                input.disabled = true; // Lock correct answers
            } else {
                input.classList.add('incorrect');
                input.classList.remove('correct');
                input.classList.add('shake');
                // Remove shake class after animation
                setTimeout(() => input.classList.remove('shake'), 400);
            }
        });

        const score = correctCount;
        const maxScore = total;

        // Update Feedback Text
        feedback.style.display = 'block';
        feedback.textContent = `You got ${correctCount} of ${total} correct.`;

        // Report to SCORM
        scorm.setScore(correctCount, total, 0);

        if (correctCount === total) {
            checkBtn.style.display = 'none';
            retryBtn.style.display = 'none'; // No retry needed if perfect
        } else {
            checkBtn.style.display = 'none';
            retryBtn.style.display = 'inline-block';
        }
    });

    retryBtn.addEventListener('click', function () {
        blanks.forEach(input => {
            // Only clear incorrect ones or clear all? 
            // H5P behavior: "Retry" usually clears everything or keeps correct ones?
            // "Show Solution" is another button often present.
            // Let's implement standard "Retry" = reset all or reset wrong.
            // For this simple task, let's reset wrong ones so they can try again.
            if (input.classList.contains('incorrect')) {
                input.value = '';
                input.classList.remove('incorrect');
            }
            // If we want to allow full retry, we might want to unlock everything?
            // H5P "Retry" usually resets the whole state.
            input.disabled = false;
            input.classList.remove('correct');
            input.classList.remove('incorrect');
            input.value = '';
        });

        feedback.style.display = 'none';
        checkBtn.style.display = 'inline-block';
        retryBtn.style.display = 'none';

        // Re-report score as 0 or incomplete?
        // scorm.setScore(0, blanks.length, 0); // Optional: reset score in LMS
    });

    // Save state on unload?
    window.addEventListener('unload', function () {
        scorm.finish();
    });
});
