/*
 * Accessibility helper shared by every Unit 5 knowledge check.
 * Loaded after each activity's own script.js. It adds keyboard and touch
 * alternatives to mouse-only interactions so the activities meet AODA /
 * WCAG 2.0 AA (2.1.1 Keyboard, 4.1.2 Name/Role/Value, 4.1.3 Status messages).
 * It does not change how any activity is scored.
 */
(function () {
  'use strict';

  function onActivate(el, fn) {
    el.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        fn(e);
      }
    });
  }

  function makeButtonLike(el, label) {
    if (el.dataset.a11y) return;
    el.dataset.a11y = '1';
    el.setAttribute('tabindex', '0');
    el.setAttribute('role', 'button');
    if (label) el.setAttribute('aria-label', label);
    onActivate(el, function () { el.click(); });
  }

  // A visually hidden live region so screen readers hear feedback.
  var live = document.createElement('div');
  live.setAttribute('aria-live', 'polite');
  live.setAttribute('role', 'status');
  live.style.cssText = 'position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap;';
  document.body.appendChild(live);
  function announce(msg) {
    live.textContent = '';
    setTimeout(function () { live.textContent = msg; }, 50);
  }

  // Feedback areas: announce when their text changes.
  document.querySelectorAll('#feedback, #feedback-container, .feedback-inline, .h5p-feedback').forEach(function (el) {
    el.setAttribute('aria-live', 'polite');
  });

  // Unlabelled text inputs (5.3 fill-in-the-blanks).
  document.querySelectorAll('input[type="text"]:not([aria-label])').forEach(function (input, i) {
    input.setAttribute('aria-label', 'Blank ' + (i + 1));
  });

  // 5.1 Mark the Words: code lines are clickable divs created by script.js.
  function enhanceCodeLines() {
    document.querySelectorAll('.code-line').forEach(function (line) {
      if (line.style.pointerEvents === 'none' || line.dataset.a11y) return;
      line.dataset.a11y = '1';
      line.setAttribute('tabindex', '0');
      line.setAttribute('role', 'checkbox');
      var sync = function () {
        line.setAttribute('aria-checked', line.classList.contains('selected') ? 'true' : 'false');
      };
      sync();
      line.addEventListener('click', function () { setTimeout(sync, 0); });
      onActivate(line, function () { line.click(); });
    });
  }
  var codeContainer = document.getElementById('code-container');
  if (codeContainer) {
    enhanceCodeLines();
    new MutationObserver(enhanceCodeLines).observe(codeContainer, { childList: true });
  }

  // Review flashcards: the card flips on click.
  var card = document.getElementById('flashcard');
  if (card) makeButtonLike(card, 'Flashcard. Press Enter to flip.');

  // 5.6 Match the Tool: tap or press Enter on a snippet, then on a description.
  var draggables = document.querySelectorAll('.draggable-item');
  var dropzones = document.querySelectorAll('.dropzone');
  if (draggables.length && dropzones.length) {
    var list = document.querySelector('.draggable-list');
    var picked = null;
    var hint = document.createElement('p');
    hint.className = 'a11y-hint';
    hint.textContent = 'No mouse? Tap or press Enter on a code snippet, then tap or press Enter on the box under its description.';
    var desc = document.querySelector('.h5p-task-description');
    if (desc) desc.insertAdjacentElement('afterend', hint);

    var setPicked = function (item) {
      if (picked) { picked.classList.remove('a11y-picked'); picked.setAttribute('aria-pressed', 'false'); }
      picked = item;
      if (item) {
        item.classList.add('a11y-picked');
        item.setAttribute('aria-pressed', 'true');
        announce('Selected ' + item.textContent.trim() + '. Now choose a description.');
      }
    };

    draggables.forEach(function (item) {
      makeButtonLike(item);
      item.setAttribute('aria-pressed', 'false');
      item.addEventListener('click', function (e) {
        e.stopPropagation();
        if (item.draggable === false) return; // already marked correct
        setPicked(picked === item ? null : item);
      });
    });

    dropzones.forEach(function (zone) {
      var text = zone.parentElement.querySelector('.dropzone-text');
      makeButtonLike(zone, 'Drop box for: ' + (text ? text.textContent.trim() : 'description'));
      zone.addEventListener('click', function () {
        if (!picked) return;
        if (zone.children.length > 0) list.appendChild(zone.children[0]);
        zone.appendChild(picked);
        announce('Placed ' + picked.textContent.trim() + ' under: ' + (text ? text.textContent.trim() : 'description'));
        setPicked(null);
      });
    });
  }

  // 5.7 Order of Operations: add Move up / Move down buttons to each line.
  var sortable = document.getElementById('sortable-list');
  if (sortable) {
    var hint2 = document.createElement('p');
    hint2.className = 'a11y-hint';
    hint2.textContent = 'No mouse? Use the up and down arrow buttons to reorder the lines.';
    var desc2 = document.querySelector('.h5p-task-description');
    if (desc2) desc2.insertAdjacentElement('afterend', hint2);

    sortable.querySelectorAll('.sortable-item').forEach(function (item) {
      var code = item.querySelector('code').textContent.trim();
      var wrap = document.createElement('span');
      wrap.className = 'a11y-move';
      [['up', '▲', 'Move up: '], ['down', '▼', 'Move down: ']].forEach(function (cfg) {
        var b = document.createElement('button');
        b.type = 'button';
        b.textContent = cfg[1];
        b.setAttribute('aria-label', cfg[2] + code);
        b.addEventListener('click', function () {
          if (item.getAttribute('draggable') === 'false') return; // locked after Check
          if (cfg[0] === 'up' && item.previousElementSibling) {
            sortable.insertBefore(item, item.previousElementSibling);
          } else if (cfg[0] === 'down' && item.nextElementSibling) {
            sortable.insertBefore(item.nextElementSibling, item);
          }
          b.focus();
          var pos = Array.prototype.indexOf.call(sortable.children, item) + 1;
          announce(code + ' is now line ' + pos + ' of ' + sortable.children.length);
        });
        wrap.appendChild(b);
      });
      item.appendChild(wrap);
    });
  }

  // Shared styles for the helpers above.
  var css = document.createElement('style');
  css.textContent =
    '.a11y-hint{font-size:.9em;color:#444;margin:.25em 0 0}' +
    '.a11y-picked{outline:3px solid #1d4ed8;outline-offset:2px}' +
    '[tabindex="0"]:focus-visible,button:focus-visible,input:focus-visible{outline:3px solid #1d4ed8;outline-offset:2px}' +
    '.a11y-move{display:inline-flex;gap:4px;margin-left:8px}' +
    '.a11y-move button{min-width:44px;min-height:44px;font-size:16px;cursor:pointer;border:1px solid #888;border-radius:6px;background:#fff}';
  document.head.appendChild(css);
})();
