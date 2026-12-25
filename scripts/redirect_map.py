"""Approved PR 3B route map: legacy GitHub Pages paths -> jonsprintlab.com.

Every target was checked live before this map was committed. Hash fragments
are kept on the contribute/credits target so the About page can land on
#credits. The /fix/ stub uses FIX_HASH_TARGETS when a legacy symptom hash
is present.
"""

from __future__ import annotations

SITE = "https://jonsprintlab.com"

# 28 sitemap routes currently published at
# https://udanax80.github.io/3d-Print-Library/sitemap.xml
ROUTES: list[tuple[str, str]] = [
    ("/", f"{SITE}/"),
    ("/glossary/", f"{SITE}/glossary"),
    ("/tags/", f"{SITE}/resources"),
    ("/buy/", f"{SITE}/tools/printer-quiz"),
    ("/buy/printers/", f"{SITE}/tools/printer-quiz"),
    ("/choose/", f"{SITE}/tools/printer-quiz"),
    ("/choose/model-sources/", f"{SITE}/resources"),
    ("/choose/printer-selector/", f"{SITE}/tools/printer-quiz"),
    ("/contribute/", f"{SITE}/about"),
    ("/contribute/credits/", f"{SITE}/about#credits"),
    ("/contribute/page-template/", f"{SITE}/about"),
    ("/design/", f"{SITE}/design"),
    ("/finish/", f"{SITE}/learn"),
    ("/fix/", f"{SITE}/print-clinic"),
    ("/fleet/", f"{SITE}/about"),
    ("/maintain/", f"{SITE}/troubleshooting"),
    ("/materials/", f"{SITE}/learn/materials"),
    ("/materials/beginner/", f"{SITE}/learn/materials"),
    ("/materials/drying-storage/", f"{SITE}/troubleshooting/wet-filament"),
    ("/materials/material-notes/", f"{SITE}/learn/materials"),
    ("/prepare/", f"{SITE}/learn/slicer-settings"),
    ("/prepare/calibration/", f"{SITE}/learn/slicer-settings"),
    ("/prepare/multi-material/", f"{SITE}/learn/materials"),
    ("/prepare/slicer-basics/", f"{SITE}/learn/slicer-settings"),
    ("/prepare/slicer-tips/", f"{SITE}/learn/slicer-settings"),
    ("/prints/", f"{SITE}/prints"),
    ("/safety/", f"{SITE}/safety"),
    ("/start/", f"{SITE}/guides/first-print"),
]

NOT_FOUND_TARGET = f"{SITE}/"

# Unknown non-empty /fix/#hash values land on the symptom index.
FIX_UNKNOWN_HASH_TARGET = f"{SITE}/troubleshooting"

# Legacy /fix/#anchor values from the MkDocs troubleshooting page.
FIX_HASH_TARGETS: dict[str, str] = {
    "bed-adhesion": f"{SITE}/troubleshooting/bed-adhesion",
    "elephants-foot": f"{SITE}/troubleshooting/elephants-foot",
    "layer-shifts": f"{SITE}/troubleshooting/layer-shift",
    "layer-shift": f"{SITE}/troubleshooting/layer-shift",
    "nozzle-clog": f"{SITE}/troubleshooting/clog",
    "clog": f"{SITE}/troubleshooting/clog",
    "spaghetti": f"{SITE}/troubleshooting/spaghetti",
    "stringing": f"{SITE}/troubleshooting/stringing",
    "under-extrusion": f"{SITE}/troubleshooting/under-extrusion",
    "warping": f"{SITE}/troubleshooting/warping",
    "wet-filament": f"{SITE}/troubleshooting/wet-filament",
    "z-banding": f"{SITE}/troubleshooting/z-banding",
}

RAW_DATA_FILES = [
    "data/index.json",
    "data/printers.json",
    "data/glossary.json",
    "data/materials.json",
    "data/troubleshooting.json",
    "prints/index.json",
    "prints/jollibee-barrel-man/print.json",
    "prints/leonida-controller-stand/print.json",
]


def stub_relpath(route: str) -> str:
    if route == "/":
        return "index.html"
    return route.strip("/") + "/index.html"


def page_url(target: str) -> str:
    return target.split("#", 1)[0]
