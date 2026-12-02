#!/usr/bin/env python3
"""Build a Brightspace (D2L) import package for one unit from the same Markdown
the website uses, so both delivery options always carry identical content.

    python tools/build_d2l_package.py            # builds dist/ICS3U-Unit5-D2L-package.zip

Import in D2L: Course Admin > Import / Export / Copy Components > Import Components
> upload the zip > select all > Continue.

The package creates ONE new content module with an HTML topic per lesson. All of the
package's files go in a single course-files folder (PKG_FOLDER), so nothing already in
the course is overwritten. Assessments (dropboxes, quizzes, discussions) are not
included: the existing ones in the course stay as they are.
"""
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

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
UNIT_DIR = "unit-5"
MODULE_TITLE = "Unit 5 Lists (package version)"
PKG_FOLDER = "Unit5-package"          # folder created in the course's Manage Files
OUT = ROOT / "dist" / "ICS3U-Unit5-D2L-package.zip"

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


def nav_lessons():
    """Unit pages in the order given by mkdocs.yml, as (title, md path)."""
    cfg = yaml.safe_load((ROOT / "mkdocs.yml").read_text())
    for entry in cfg["nav"]:
        if isinstance(entry, dict):
            (_, children), = entry.items()
            if isinstance(children, list) and any(UNIT_DIR in str(c) for c in children):
                out = []
                for c in children:
                    if isinstance(c, str):
                        out.append(("Unit 5 Overview", c))
                    else:
                        (t, p), = c.items()
                        out.append((t, p))
                return out
    sys.exit("Unit not found in mkdocs.yml nav")


def to_html(md_path: Path, title: str) -> str:
    text = md_path.read_text(encoding="utf-8")
    body = markdown.markdown(text, extensions=MD_EXTENSIONS, extension_configs=MD_CONFIG)
    # Website paths are relative to a directory URL (/unit-5/lesson/); in D2L every
    # page sits next to activities/ and videos/ in PKG_FOLDER.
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
    lessons = nav_lessons()
    build = ROOT / "dist" / "d2l-build"
    shutil.rmtree(build, ignore_errors=True)
    pkg = build / PKG_FOLDER
    pkg.mkdir(parents=True)
    shutil.copytree(DOCS / UNIT_DIR / "activities", pkg / "activities")
    shutil.copytree(DOCS / UNIT_DIR / "videos", pkg / "videos")

    items, resources = [], []
    for title, rel in lessons:
        src = DOCS / rel
        name = "unit-5-overview.html" if src.name == "index.md" else src.stem + ".html"
        (pkg / name).write_text(to_html(src, title), encoding="utf-8")
        rid = "RES_" + uuid.uuid4().hex[:12]
        items.append(f'                <item identifier="ITEM_{rid}" identifierref="{rid}" completion_type="2">\n'
                     f'                    <title>{escape(title)}</title>\n                </item>')
        resources.append(f'        <resource identifier="{rid}" type="webcontent" d2l_2p0:material_type="content" '
                         f'd2l_2p0:link_target="" href="{PKG_FOLDER}/{name}" title="" />')

    manifest = f"""<?xml version="1.0" encoding="UTF-8"?>
<manifest identifier="ICS3U_UNIT5_PACKAGE" xmlns:d2l_2p0="http://desire2learn.com/xsd/d2lcp_v2p0" xmlns:imsmd="http://www.imsglobal.org/xsd/imsmd_rootv1p2p1" xmlns="http://www.imsglobal.org/xsd/imscp_v1p1">
    <metadata>
        <imsmd:lom><imsmd:general>
            <imsmd:title><imsmd:langstring xml:lang="en-ca">ICS3U {escape(MODULE_TITLE)}</imsmd:langstring></imsmd:title>
            <imsmd:language>en-ca</imsmd:language>
        </imsmd:general></imsmd:lom>
    </metadata>
    <organizations default="d2l_orgs">
        <organization identifier="d2l_org">
            <item identifier="ITEM_MODULE" identifierref="RES_MODULE" completion_type="2">
                <title>{escape(MODULE_TITLE)}</title>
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

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.unlink(missing_ok=True)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(build.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(build).as_posix())
    print(f"Built {OUT.relative_to(ROOT)} with {len(lessons)} topics")


if __name__ == "__main__":
    main()
