#!/usr/bin/env python3
"""Build a Brightspace (D2L) import package for one unit of any course, from the same
Markdown the website uses, so both delivery options always carry identical content.

    python toolkit/d2l-package/build_d2l_package.py ics3u unit-5
        -> dist/ICS3U-Unit5-D2L-package.zip

The first argument is the course folder under courses/, the second the unit folder
under that course's docs/. The unit must be a section in the course's mkdocs.yml nav.

Import in D2L: Course Admin > Import / Export / Copy Components > Import Components
> upload the zip > select all > Continue.

The package creates ONE new content module with an HTML topic per lesson. All of the
package's files go in a single course-files folder (e.g. Unit5-package/), so nothing already in
the course is overwritten. Assessments (dropboxes, quizzes, discussions) are not
included: the existing ones in the course stay as they are.
"""
import argparse
import re
import shutil
import sys
import uuid
import zipfile
from html import escape
from pathlib import Path

import markdown
import yaml
from pygments.formatters import HtmlFormatter

ROOT = Path(__file__).resolve().parents[2]          # repository root
SHARED_ACTIVITY_FILES = ROOT / "toolkit" / "activities"

MD_EXTENSIONS = [
    "admonition", "attr_list", "md_in_html", "tables",
    "pymdownx.details", "pymdownx.superfences", "pymdownx.inlinehilite",
    "pymdownx.highlight",
]
MD_CONFIG = {"pymdownx.highlight": {"use_pygments": True, "css_class": "highlight"}}

CSS = """
body { margin: 0; background: #ffffff; color: #1f2328;
  font-family: Lato, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; font-size: 18px; line-height: 1.65; }
main { max-width: 900px; margin: 0 auto; padding: 8px 16px 32px; }
h1 { font-size: 1.8em; font-weight: 400; color: #333; margin: .4em 0 .6em; }
h2 { font-size: 1.35em; font-weight: 500; color: #005a9c; border-bottom: 2px solid #005a9c; padding-bottom: 4px; margin-top: 1.6em; }
h3 { font-size: 1.12em; color: #333; margin-top: 1.4em; }
a { color: #0b5cad; }
a:focus-visible, button:focus-visible, summary:focus-visible { outline: 3px solid #1d4ed8; outline-offset: 2px; }
code { font-family: Consolas, "Courier New", monospace; font-size: .9em; background: #f2f4f7; padding: .1em .3em; border-radius: 4px; }
pre { overflow-x: auto; }
.highlight pre, pre { background: #f6f8fa; border: 1px solid #d0d7de; border-radius: 6px; padding: 12px; }
.highlight pre code, pre code { background: none; padding: 0; font-size: .92em; }
hr { border: 0; border-top: 1px solid #d0d7de; margin: 2em 0; }
table { border-collapse: collapse; width: 100%; margin: 1em 0; }
th, td { border: 1px solid #d0d7de; padding: 8px 10px; text-align: left; vertical-align: top; }
th { background: #f6f8fa; }
.admonition, details { border-left: 5px solid #448aff; background: #f3f7ff; border-radius: 0 8px 8px 0; padding: 4px 16px 8px; margin: 1.2em 0; }
.admonition-title, details > summary { font-weight: 700; margin: 8px 0 4px; }
details > summary { cursor: pointer; }
.admonition.abstract { border-color: #00b0ff; background: #eef9ff; }
.admonition.warning  { border-color: #d9822b; background: #fff4e6; }
.admonition.success  { border-color: #2d8a48; background: #e6ffed; }
.admonition.info     { border-color: #00b8d4; background: #e9fbfd; }
details.example      { border-color: #7c4dff; background: #f5f1ff; }
details.note         { border-color: #448aff; }
.embed-frame { border: 1px solid #d0d7de; border-radius: 8px; overflow: hidden; margin: 1em 0 .4em; }
.embed-frame iframe { display: block; width: 100%; border: 0; }
.embed-frame iframe.activity { height: 620px; }
.embed-frame iframe.editor { height: 480px; }
.embed-links { font-size: .85em; margin: 0 0 1.5em; }
video { width: 100%; height: auto; border-radius: 8px; background: #000; }
"""


def load_config(course_dir: Path) -> dict:
    # mkdocs.yml may use !!python tags; only plain keys are needed here.
    class Loader(yaml.SafeLoader):
        pass
    Loader.add_multi_constructor("", lambda loader, suffix, node: None)
    return yaml.load((course_dir / "mkdocs.yml").read_text(encoding="utf-8"), Loader=Loader)


def unit_names(unit_dir: str, section_title: str):
    """'unit-5', 'Unit 5 – Lists' -> ('Unit 5', 'Unit 5 Lists', 'Unit5')."""
    m = re.search(r"(\d+)", unit_dir)
    num = m.group(1) if m else unit_dir
    short = f"Unit {num}"
    long = re.sub(r"\s*[–—:-]\s*", " ", section_title).strip() or short
    return short, long, f"Unit{num}"


def nav_lessons(cfg: dict, unit_dir: str):
    """(section title, [(title, md path), ...]) for the unit, in mkdocs.yml nav order."""
    for entry in cfg["nav"]:
        if isinstance(entry, dict):
            (section, children), = entry.items()
            if isinstance(children, list) and any(f"{unit_dir}/" in str(c) for c in children):
                short = unit_names(unit_dir, section)[0]
                out = []
                for c in children:
                    if isinstance(c, str):
                        out.append((f"{short} Overview", c))
                    else:
                        (t, p), = c.items()
                        out.append((t, p))
                return section, out
    sys.exit(f"{unit_dir} not found as a section in mkdocs.yml nav")


def to_html(md_path: Path, title: str) -> str:
    text = md_path.read_text(encoding="utf-8")
    body = markdown.markdown(text, extensions=MD_EXTENSIONS, extension_configs=MD_CONFIG)
    # Website paths are relative to a directory URL (/unit-N/lesson/); in D2L every
    # page sits next to activities/ and videos/ in the package folder.
    body = body.replace('"../activities/', '"activities/').replace('"../videos/', '"videos/')
    # Links between lessons: lesson.md -> lesson.html
    body = re.sub(r'href="([\w.\-]+)\.md"', r'href="\1.html"', body)
    pyg = HtmlFormatter(style="friendly").get_style_defs(".highlight")
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<style>{CSS}
{pyg}</style></head>
<body><main>
{body}
</main></body></html>
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("course", help="course folder under courses/, e.g. ics3u")
    ap.add_argument("unit", help="unit folder under the course's docs/, e.g. unit-5")
    args = ap.parse_args()

    course_dir = ROOT / "courses" / args.course
    if not (course_dir / "mkdocs.yml").exists():
        sys.exit(f"No course at {course_dir.relative_to(ROOT)} (expected mkdocs.yml there)")
    cfg = load_config(course_dir)
    docs = course_dir / cfg.get("docs_dir", "docs")
    code = ((cfg.get("extra") or {}).get("course") or {}).get("code") or args.course.upper()
    section, lessons = nav_lessons(cfg, args.unit)
    _, unit_long, unit_tag = unit_names(args.unit, section)
    module_title = f"{unit_long} (package version)"
    pkg_folder = f"{unit_tag}-package"           # folder created in the course's Manage Files
    out = ROOT / "dist" / f"{code}-{unit_tag}-D2L-package.zip"

    build = ROOT / "dist" / "d2l-build"
    shutil.rmtree(build, ignore_errors=True)
    pkg = build / pkg_folder
    pkg.mkdir(parents=True)
    unit_src = docs / args.unit
    if (unit_src / "activities").is_dir():
        shutil.copytree(unit_src / "activities", pkg / "activities")
        for f in SHARED_ACTIVITY_FILES.glob("*.js"):
            shutil.copy2(f, pkg / "activities" / f.name)
    if (unit_src / "videos").is_dir():
        shutil.copytree(unit_src / "videos", pkg / "videos")

    items, resources = [], []
    for title, rel in lessons:
        src = docs / rel
        name = f"{args.unit}-overview.html" if src.name == "index.md" else src.stem + ".html"
        (pkg / name).write_text(to_html(src, title), encoding="utf-8")
        rid = "RES_" + uuid.uuid4().hex[:12]
        items.append(f'                <item identifier="ITEM_{rid}" identifierref="{rid}" completion_type="2">\n'
                     f'                    <title>{escape(title)}</title>\n                </item>')
        resources.append(f'        <resource identifier="{rid}" type="webcontent" d2l_2p0:material_type="content" '
                         f'd2l_2p0:link_target="" href="{pkg_folder}/{name}" title="" />')

    manifest_id = re.sub(r"\W", "_", f"{code}_{unit_tag}_PACKAGE").upper()
    manifest = f"""<?xml version="1.0" encoding="UTF-8"?>
<manifest identifier="{manifest_id}" xmlns:d2l_2p0="http://desire2learn.com/xsd/d2lcp_v2p0" xmlns:imsmd="http://www.imsglobal.org/xsd/imsmd_rootv1p2p1" xmlns="http://www.imsglobal.org/xsd/imscp_v1p1">
    <metadata>
        <imsmd:lom><imsmd:general>
            <imsmd:title><imsmd:langstring xml:lang="en-ca">{escape(code)} {escape(module_title)}</imsmd:langstring></imsmd:title>
            <imsmd:language>en-ca</imsmd:language>
        </imsmd:general></imsmd:lom>
    </metadata>
    <organizations default="d2l_orgs">
        <organization identifier="d2l_org">
            <item identifier="ITEM_MODULE" identifierref="RES_MODULE" completion_type="2">
                <title>{escape(module_title)}</title>
{chr(10).join(items)}
            </item>
        </organization>
    </organizations>
    <resources>
        <resource identifier="RES_MODULE" type="webcontent" d2l_2p0:material_type="contentmodule" d2l_2p0:link_target="" href="" title="" />
{chr(10).join(resources)}
    </resources>
</manifest>
"""
    (build / "imsmanifest.xml").write_text(manifest, encoding="utf-8")

    out.parent.mkdir(parents=True, exist_ok=True)
    out.unlink(missing_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(build.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(build).as_posix())
    print(f"Built {out.relative_to(ROOT)} with {len(lessons)} topics")


if __name__ == "__main__":
    main()
