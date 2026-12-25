#!/usr/bin/env python3
"""Verify redirect stubs and live jonsprintlab.com targets."""

from __future__ import annotations

import argparse
import html.parser
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from redirect_map import (  # noqa: E402
    FIX_HASH_TARGETS,
    FIX_UNKNOWN_HASH_TARGET,
    NOT_FOUND_TARGET,
    RAW_DATA_FILES,
    ROUTES,
    page_url,
    stub_relpath,
)

USER_AGENT = "3d-Print-Library-PR3B-verify/1.0"


class StubParser(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.canonical: str | None = None
        self.robots: str | None = None
        self.refresh: str | None = None
        self.hrefs: list[str] = []
        self.scripts: list[str] = []
        self._in_script = False
        self._script_chunks: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        data = {key: (value or "") for key, value in attrs}
        if tag == "link" and data.get("rel") == "canonical":
            self.canonical = data.get("href")
        elif tag == "meta" and data.get("name") == "robots":
            self.robots = data.get("content")
        elif tag == "meta" and data.get("http-equiv", "").lower() == "refresh":
            self.refresh = data.get("content")
        elif tag == "a" and data.get("href"):
            self.hrefs.append(data["href"])
        elif tag == "script":
            self._in_script = True
            self._script_chunks = []

    def handle_endtag(self, tag: str) -> None:
        if tag == "script" and self._in_script:
            self.scripts.append("".join(self._script_chunks))
            self._in_script = False

    def handle_data(self, data: str) -> None:
        if self._in_script:
            self._script_chunks.append(data)


def fail(message: str) -> None:
    raise SystemExit(message)


def fetch(url: str) -> tuple[int, str]:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            body = response.read().decode("utf-8", "replace")
            return response.status, body
    except urllib.error.HTTPError as exc:
        return exc.code, ""


def parse_stub(path: Path) -> StubParser:
    parser = StubParser()
    parser.feed(path.read_text(encoding="utf-8"))
    return parser


def refresh_url(content: str | None) -> str | None:
    if not content:
        return None
    marker = "url="
    index = content.lower().find(marker)
    if index < 0:
        return None
    return content[index + len(marker) :].strip()


def assert_stub(path: Path, target: str, *, require_hash_map: bool = False) -> None:
    parsed = parse_stub(path)
    if parsed.canonical != target:
        fail(f"{path}: canonical {parsed.canonical!r} != {target!r}")
    if parsed.robots != "noindex, follow":
        fail(f"{path}: robots {parsed.robots!r}")
    if refresh_url(parsed.refresh) != target:
        fail(f"{path}: meta refresh {parsed.refresh!r} does not point at {target}")
    if target not in parsed.hrefs:
        fail(f"{path}: fallback link to {target} is missing")
    script = "\n".join(parsed.scripts)
    if "window.location.replace" not in script:
        fail(f"{path}: missing window.location.replace")
    if target not in script and not require_hash_map:
        fail(f"{path}: script does not mention {target}")
    if require_hash_map:
        for anchor, dest in FIX_HASH_TARGETS.items():
            if anchor not in script or dest not in script:
                fail(f"{path}: hash map missing {anchor} -> {dest}")
        if FIX_UNKNOWN_HASH_TARGET not in script:
            fail(f"{path}: unknown-hash fallback {FIX_UNKNOWN_HASH_TARGET} is missing")
        if "if(!key)" not in script.replace(" ", ""):
            fail(f"{path}: empty-hash path must keep the print-clinic fallback")


def verify_files(site: Path) -> None:
    if len(ROUTES) != 28:
        fail(f"route map must contain 28 routes, found {len(ROUTES)}")
    expected = [site / stub_relpath(route) for route, _ in ROUTES] + [site / "404.html"]
    missing = [str(path.relative_to(site)) for path in expected if not path.is_file()]
    if missing:
        fail("missing stub files: " + ", ".join(missing))
    if not (site / ".nojekyll").is_file():
        fail("missing .nojekyll")
    robots = site / "robots.txt"
    if not robots.is_file():
        fail("missing robots.txt")
    robots_text = robots.read_text(encoding="utf-8")
    if "Disallow: /" in robots_text:
        fail("robots.txt must not Disallow: /")
    if "Sitemap: https://jonsprintlab.com/sitemap.xml" not in robots_text:
        fail("robots.txt must point Sitemap: to https://jonsprintlab.com/sitemap.xml")
    if (site / "sitemap.xml").exists() or (site / "sitemap.xml.gz").exists():
        fail("published artifact must not include sitemap.xml or sitemap.xml.gz")

    html_files = sorted(path.relative_to(site).as_posix() for path in site.rglob("*.html"))
    expected_html = sorted(
        [stub_relpath(route) for route, _ in ROUTES] + ["404.html"]
    )
    if html_files != expected_html:
        fail(f"unexpected HTML files: {html_files}")

    for route, target in ROUTES:
        assert_stub(site / stub_relpath(route), target, require_hash_map=(route == "/fix/"))
    assert_stub(site / "404.html", NOT_FOUND_TARGET)
    verify_preserved_assets(site)


def _repo_files(rel_dir: str) -> list[Path]:
    root = ROOT / rel_dir
    return sorted(path for path in root.rglob("*") if path.is_file())


def verify_preserved_assets(site: Path) -> dict[str, int]:
    prints_index_json = site / "prints" / "index.json"
    prints_index_html = site / "prints" / "index.html"
    if not prints_index_json.is_file():
        fail("site/prints/index.json is missing")
    if not prints_index_html.is_file():
        fail("site/prints/index.html is missing")

    missing: list[str] = []
    for rel_dir in ("data", "prints"):
        for src in _repo_files(rel_dir):
            dest = site / src.relative_to(ROOT)
            if not dest.is_file():
                missing.append(dest.relative_to(site).as_posix())
            elif dest.read_bytes() != src.read_bytes():
                fail(f"{dest.relative_to(site).as_posix()} does not match repo {src.relative_to(ROOT).as_posix()}")
    if missing:
        fail("preserved files missing from site: " + ", ".join(missing))

    data_files = [path for path in (site / "data").rglob("*") if path.is_file()]
    prints_preserved = [
        path
        for path in (site / "prints").rglob("*")
        if path.is_file() and path.name != "index.html"
    ]
    counts = {
        "data_json": sum(1 for path in data_files if path.suffix == ".json"),
        "data_total": len(data_files),
        "prints_json": sum(1 for path in prints_preserved if path.suffix == ".json"),
        "prints_preserved": len(prints_preserved),
    }
    print(f"site/prints/index.json coexists with site/prints/index.html")
    print(f"JSON files in site/data/: {counts['data_json']}")
    print(f"Total files in site/data/: {counts['data_total']}")
    print(f"JSON files in site/prints/: {counts['prints_json']}")
    print(
        "Total preserved files in site/prints/: "
        f"{counts['prints_preserved']} (plus site/prints/index.html)"
    )
    return counts


def verify_live() -> list[tuple[str, str, int]]:
    rows: list[tuple[str, str, int]] = []
    targets = (
        [target for _, target in ROUTES]
        + [NOT_FOUND_TARGET, FIX_UNKNOWN_HASH_TARGET]
        + list(FIX_HASH_TARGETS.values())
    )
    seen: dict[str, str] = {}
    for target in targets:
        url = page_url(target)
        if url in seen:
            body = seen[url]
        else:
            status, body = fetch(url)
            rows.append((url, target, status))
            if status != 200:
                fail(f"live target {url} returned HTTP {status}")
            seen[url] = body
        if target.endswith("#credits") and 'id="credits"' not in body:
            fail("https://jonsprintlab.com/about is missing id=\"credits\"")
        if target.endswith("#credits"):
            rows.append((url + "#credits", target, 200))
    return rows


def verify_raw_files() -> None:
    missing = [rel for rel in RAW_DATA_FILES if not (ROOT / rel).is_file()]
    if missing:
        fail("raw data files missing from main checkout: " + ", ".join(missing))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", default="site")
    parser.add_argument("--skip-live", action="store_true")
    args = parser.parse_args()
    site = Path(args.site)
    if not site.is_absolute():
        site = ROOT / site

    verify_raw_files()
    verify_files(site)
    print(f"Parsed {len(ROUTES)} route stubs + 404.html in {site}")

    if args.skip_live:
        print("Skipped live HTTP checks")
        return

    rows = verify_live()
    print("Live jonsprintlab.com targets:")
    for url, target, status in rows:
        extra = " (#credits present)" if target.endswith("#credits") else ""
        print(f"  {status} {url}{extra}")
    print("All checked targets returned HTTP 200")


if __name__ == "__main__":
    main()
