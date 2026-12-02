/* ICS3U site helpers.
 * 1. "Open in new tab" always points at this page without ?embed=1.
 * 2. Knowledge-check iframes (same site) grow to fit their content, so
 *    students never scroll inside a box inside a box.
 */
(function () {
  "use strict";

  var link = document.querySelector("[data-open-new-tab]");
  if (link) {
    var url = new URL(window.location.href);
    url.searchParams.delete("embed");
    url.hash = "";
    link.href = url.toString();
  }

  function fit(frame) {
    try {
      var doc = frame.contentDocument;
      if (!doc || !doc.body) return;
      var h = Math.max(doc.body.scrollHeight, doc.documentElement.scrollHeight);
      if (h > 0) frame.style.height = (h + 16) + "px";
    } catch (e) { /* different origin: keep the default height */ }
  }

  document.querySelectorAll("iframe.activity").forEach(function (frame) {
    frame.addEventListener("load", function () {
      fit(frame);
      try {
        var ro = new ResizeObserver(function () { fit(frame); });
        ro.observe(frame.contentDocument.body);
      } catch (e) { /* older browser: one-time fit is fine */ }
    });
    fit(frame);
  });
})();
