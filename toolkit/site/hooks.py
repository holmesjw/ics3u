"""MkDocs hook shared by every course site.

Knowledge-check activities load `../activity-a11y.js` (keyboard/touch support and
screen-reader feedback). The one real copy lives in toolkit/activities/; this hook
serves it next to every unit's activities/ folder, so courses never keep their own copy.
The D2L package builder does the same when it zips a unit.
"""
from pathlib import Path

from mkdocs.structure.files import File

SHARED = Path(__file__).resolve().parent.parent / "activities"
SHARED_FILES = ["activity-a11y.js"]


def on_files(files, config):
    folders = {
        f.src_uri.rsplit("/activities/", 1)[0] + "/activities"
        for f in files
        if "/activities/" in f.src_uri or f.src_uri.startswith("activities/")
    }
    for folder in sorted(folders):
        folder = folder.lstrip("/")
        for name in SHARED_FILES:
            uri = f"{folder}/{name}"
            if files.get_file_from_path(uri) is None:
                files.append(File.generated(config, uri, abs_src_path=str(SHARED / name)))
    return files
