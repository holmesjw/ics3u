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

    const list = document.getElementById('sortable-list');
    let draggedItem = null;

    // Drag and Drop Events for Sorting
    list.addEventListener('dragstart', function (e) {
        draggedItem = e.target;
        // Ensure we are dragging the li
        if (!draggedItem.classList.contains('sortable-item')) {
            draggedItem = draggedItem.closest('.sortable-item');
        }
        if (draggedItem) {
            e.dataTransfer.effectAllowed = 'move';
            e.dataTransfer.setData('text/html', draggedItem.innerHTML); // Not really used but good practice
            setTimeout(() => draggedItem.classList.add('dragging'), 0);
        }
    });

    list.addEventListener('dragend', function () {
        if (draggedItem) {
            draggedItem.classList.remove('dragging');
            draggedItem = null;
        }
    });

    list.addEventListener('dragover', function (e) {
        e.preventDefault();
        const afterElement = getDragAfterElement(list, e.clientY);
        const dragging = document.querySelector('.dragging');
        if (afterElement == null) {
            list.appendChild(dragging);
        } else {
            list.insertBefore(dragging, afterElement);
        }
    });

    // Helper to determine where to drop
    function getDragAfterElement(container, y) {
        const draggableElements = [...container.querySelectorAll('.sortable-item:not(.dragging)')];

        return draggableElements.reduce((closest, child) => {
            const box = child.getBoundingClientRect();
            const offset = y - box.top - box.height / 2;
            if (offset < 0 && offset > closest.offset) {
                return { offset: offset, element: child };
            } else {
                return closest;
            }
        }, { offset: Number.NEGATIVE_INFINITY }).element;
    }

    // CHECK LOGIC
    const checkBtn = document.getElementById('check-btn');
    const retryBtn = document.getElementById('retry-btn');
    const feedback = document.getElementById('feedback');
    const correctOrder = ["1", "2", "3", "4", "5"];

    checkBtn.addEventListener('click', function () {
        const items = document.querySelectorAll('.sortable-item');
        let correctCount = 0;
        let total = items.length;

        items.forEach((item, index) => {
            const id = item.getAttribute('data-id');
            // Check if item at this index matches correct ID for this index
            // correctOrder[0] is "1", so index 0 should have data-id="1"
            if (id === correctOrder[index]) {
                correctCount++;
                item.classList.add('correct');
                item.classList.remove('incorrect');
            } else {
                item.classList.add('incorrect');
                item.classList.remove('correct');
            }

            // Disable dragging after check?
            item.setAttribute('draggable', 'false');
        });

        // Feedback
        feedback.style.display = 'block';
        feedback.textContent = `You got ${correctCount} of ${total} correct immediately.`;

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
        const items = document.querySelectorAll('.sortable-item');
        items.forEach(item => {
            item.classList.remove('correct');
            item.classList.remove('incorrect');
            item.setAttribute('draggable', 'true');
        });

        // Randomize order on retry? Or just leave as is for them to fix?
        // Let's shuffle for a fresh try
        for (let i = list.children.length; i >= 0; i--) {
            list.appendChild(list.children[Math.random() * i | 0]);
        }

        feedback.style.display = 'none';
        checkBtn.style.display = 'inline-block';
        retryBtn.style.display = 'none';
    });

    window.addEventListener('unload', function () {
        scorm.finish();
    });
});
