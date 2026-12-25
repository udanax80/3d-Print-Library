#!/usr/bin/env python3
"""Build the GitHub Pages redirect-stub artifact for PR 3B."""

from __future__ import annotations

import argparse
import html
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from redirect_map import (  # noqa: E402
    FIX_HASH_TARGETS,
    FIX_UNKNOWN_HASH_TARGET,
    NOT_FOUND_TARGET,
    ROUTES,
    stub_relpath,
)

STYLE = """
    :root { color-scheme: light dark; }
    body {
      margin: 0;
      font-family: Georgia, "Times New Roman", serif;
      line-height: 1.5;
      background: #f6f3ee;
      color: #1f2933;
    }
    main {
      max-width: 36rem;
      margin: 0 auto;
      padding: 2.5rem 1.25rem 3rem;
    }
    h1 { font-size: 1.6rem; font-weight: 600; margin: 0 0 0.75rem; }
    p { margin: 0 0 1rem; }
    a { color: #0f5f56; }
    @media (prefers-color-scheme: dark) {
      body { background: #172026; color: #e8eef2; }
      a { color: #8fd4c8; }
    }
""".strip()


def _script(
    target: str,
    hash_map: dict[str, str] | None,
    unknown_hash_target: str | None = None,
) -> str:
    if not hash_map:
        return f"window.location.replace({json.dumps(target)});"
    unknown = unknown_hash_target or target
    return (
        "(function(){"
        f"var noHash={json.dumps(target)};"
        f"var unknownHash={json.dumps(unknown)};"
        f"var map={json.dumps(hash_map, sort_keys=True)};"
        "var key=(location.hash||'').replace(/^#/, '').split('?')[0];"
        "if(!key){window.location.replace(noHash);return;}"
        "window.location.replace(map[key]||unknownHash);"
        "})();"
    )


def render_stub(
    target: str,
    *,
    hash_map: dict[str, str] | None = None,
    unknown_hash_target: str | None = None,
    not_found: bool = False,
) -> str:
    safe_target = html.escape(target, quote=True)
    heading = "This page has moved" if not not_found else "This address is no longer a guide"
    detail = (
        "Jon's Print Lab now lives on jonsprintlab.com. You will be sent there automatically."
        if not not_found
        else "The old GitHub Pages copy of Jon's Print Lab now points at jonsprintlab.com."
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Moved to Jon's Print Lab</title>
  <link rel="canonical" href="{safe_target}">
  <meta name="robots" content="noindex, follow">
  <meta http-equiv="refresh" content="0; url={safe_target}">
  <style>
    {STYLE}
  </style>
  <script>{_script(target, hash_map, unknown_hash_target)}</script>
</head>
<body>
  <main>
    <h1>{heading}</h1>
    <p>{detail}</p>
    <p><a href="{safe_target}">Continue to {safe_target}</a></p>
  </main>
</body>
</html>
"""


def _copy_tree(src: Path, dest: Path) -> None:
    if not src.is_dir():
        raise SystemExit(f"missing source directory: {src}")
    shutil.copytree(src, dest)


def build(out_dir: Path) -> None:
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)

    # Preserve dashboard assets so GitHub Pages still serves data/ and prints/.
    _copy_tree(ROOT / "data", out_dir / "data")
    _copy_tree(ROOT / "prints", out_dir / "prints")

    for route, target in ROUTES:
        path = out_dir / stub_relpath(route)
        path.parent.mkdir(parents=True, exist_ok=True)
        hash_map = FIX_HASH_TARGETS if route == "/fix/" else None
        unknown_hash_target = FIX_UNKNOWN_HASH_TARGET if route == "/fix/" else None
        path.write_text(
            render_stub(
                target,
                hash_map=hash_map,
                unknown_hash_target=unknown_hash_target,
            ),
            encoding="utf-8",
        )

    (out_dir / "404.html").write_text(
        render_stub(NOT_FOUND_TARGET, not_found=True), encoding="utf-8"
    )
    (out_dir / ".nojekyll").write_text("", encoding="utf-8")
    (out_dir / "robots.txt").write_text(
        "User-agent: *\nAllow: /\nSitemap: https://jonsprintlab.com/sitemap.xml\n",
        encoding="utf-8",
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default="site", help="Output directory for the Pages artifact")
    args = parser.parse_args()
    out_dir = Path(args.out)
    if not out_dir.is_absolute():
        out_dir = ROOT / out_dir
    build(out_dir)
    print(f"Wrote redirect stubs to {out_dir}")


if __name__ == "__main__":
    main()
