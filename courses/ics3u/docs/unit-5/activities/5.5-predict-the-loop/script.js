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
        console.log("Reporting Score: " + score + "/" + max); // LOGGING FOR VERIFICATION
        if (this.connection) {
            this.connection.LMSSetValue("cmi.core.score.raw", score);
            this.connection.LMSSetValue("cmi.core.score.max", max);
            this.connection.LMSSetValue("cmi.core.score.min", min);

            var status = (score >= max) ? "passed" : "incomplete";
            if (score === max) {
                this.connection.LMSSetValue("cmi.core.lesson_status", "passed");
            } else {
                this.connection.LMSSetValue("cmi.core.lesson_status", "failed");
            }

            this.connection.LMSCommit("");
            console.log("SCORM Commit Successful");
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

            if (userAnswer === correctAnswer) {
                correctCount++;
                input.classList.add('correct');
                input.classList.remove('incorrect');
                input.disabled = true;
            } else {
                input.classList.add('incorrect');
                input.classList.remove('correct');
                input.classList.add('shake');
                setTimeout(() => input.classList.remove('shake'), 400);
            }
        });

        // Update Feedback Text
        feedback.style.display = 'block';
        feedback.textContent = `You got ${correctCount} of ${total} correct.`;

        // Report to SCORM
        scorm.setScore(correctCount, total, 0);

        if (correctCount === total) {
            checkBtn.style.display = 'none';
            retryBtn.style.display = 'none';
        } else {
            checkBtn.style.display = 'none';
            retryBtn.style.display = 'inline-block';
        }
    });

    retryBtn.addEventListener('click', function () {
        blanks.forEach(input => {
            if (input.classList.contains('incorrect')) {
                input.value = '';
                input.classList.remove('incorrect');
            }
            input.disabled = false;
            input.classList.remove('correct');
            input.classList.remove('incorrect');
            input.value = '';
        });

        feedback.style.display = 'none';
        checkBtn.style.display = 'inline-block';
        retryBtn.style.display = 'none';
    });

    window.addEventListener('unload', function () {
        scorm.finish();
    });
});
