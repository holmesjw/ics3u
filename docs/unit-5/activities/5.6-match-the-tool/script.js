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

    const draggables = document.querySelectorAll('.draggable-item');
    const dropzones = document.querySelectorAll('.dropzone');
    const checkBtn = document.getElementById('check-btn');
    const retryBtn = document.getElementById('retry-btn');
    const feedback = document.getElementById('feedback');
    const draggableList = document.querySelector('.draggable-list');

    let draggedItem = null;

    // Drag Events
    draggables.forEach(draggable => {
        draggable.addEventListener('dragstart', function (e) {
            draggedItem = this;
            e.dataTransfer.setData('text/plain', this.id);
            setTimeout(() => this.style.opacity = '0.5', 0);
        });

        draggable.addEventListener('dragend', function () {
            draggedItem = null;
            this.style.opacity = '1';
        });
    });

    // Dropzone Events
    dropzones.forEach(zone => {
        zone.addEventListener('dragover', function (e) {
            e.preventDefault(); // Allow drop
            this.classList.add('drag-over');
        });

        zone.addEventListener('dragleave', function () {
            this.classList.remove('drag-over');
        });

        zone.addEventListener('drop', function (e) {
            e.preventDefault();
            this.classList.remove('drag-over');

            // If zone already has an item, return it to list or swap?
            // Simple approach: Only accept if empty, or swap with existing
            if (this.children.length > 0) {
                // If there's already an item, move it back to list
                const existing = this.children[0];
                draggableList.appendChild(existing);
            }

            if (draggedItem) {
                this.appendChild(draggedItem);
            }
        });
    });

    // Also allow dropping back to list
    draggableList.addEventListener('dragover', function (e) {
        e.preventDefault();
    });

    draggableList.addEventListener('drop', function (e) {
        e.preventDefault();
        if (draggedItem) {
            this.appendChild(draggedItem);
        }
    });

    // CHECK LOGIC
    checkBtn.addEventListener('click', function () {
        let correctCount = 0;
        let total = 3; // Hardcoded 3 pairs

        // Iterate dropzones to check contents
        dropzones.forEach(zone => {
            const zoneMatch = zone.getAttribute('data-match');
            if (zone.children.length > 0) {
                const item = zone.children[0];
                const itemMatch = item.getAttribute('data-match');

                if (zoneMatch === itemMatch) {
                    correctCount++;
                    item.classList.add('correct');
                    item.classList.remove('incorrect');
                    item.draggable = false;
                } else {
                    item.classList.add('incorrect');
                    item.classList.remove('correct');
                }
            }
        });

        // Feedback
        feedback.style.display = 'block';
        feedback.textContent = `You got ${correctCount} of ${total} correct.`;

        // SCORM
        scorm.setScore(correctCount, total);

        if (correctCount === total) {
            checkBtn.style.display = 'none';
            retryBtn.style.display = 'none';
        } else {
            checkBtn.style.display = 'none';
            retryBtn.style.display = 'inline-block';
        }
    });

    // RETRY LOGIC
    retryBtn.addEventListener('click', function () {
        // Move incorrect items back to list
        const items = document.querySelectorAll('.draggable-item');
        items.forEach(item => {
            if (!item.classList.contains('correct')) {
                draggableList.appendChild(item);
                item.classList.remove('incorrect');
                item.draggable = true;
            } else {
                // Keep correct ones in place? Or reset all?
                // H5P usually keeps correct ones.
                // But if they want to maximize score, maybe reset all?
                // Let's reset ONLY incorrect ones as per standard drill.
            }
            // Actually, if we want full retry, we should reset everything to be safe
            // or let user fix mistakes.
            // Let's just remove 'incorrect' class and allow re-dragging.

            // If item is in a dropzone and incorrect, move it back?
            if (item.classList.contains('incorrect')) {
                draggableList.appendChild(item);
                item.classList.remove('incorrect');
            }
        });

        // Hide feedback
        feedback.style.display = 'none';
        checkBtn.style.display = 'inline-block';
        retryBtn.style.display = 'none';
    });

    window.addEventListener('unload', function () {
        scorm.finish();
    });
});
