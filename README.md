# 3d-Print-Library

The public guides now live at **[https://jonsprintlab.com/](https://jonsprintlab.com/)**.

This repository still holds the machine-readable catalogs and print files. Dashboards and the live site fetch those files from git `main` on `raw.githubusercontent.com`. Do not rename or remove files under [`data/`](data/) or [`prints/`](prints/).

`https://udanax80.github.io/3d-Print-Library/` is being retired as a duplicate of the live site. After the redirect-stub change is merged, GitHub Pages will publish lightweight HTML stubs that send visitors to the matching page on [jonsprintlab.com](https://jonsprintlab.com/). The MkDocs sources under `docs/` stay in git for history; they are no longer the published website.

Written content and original print files, except third-party models with their own licenses shown on each print card, are licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). See [LICENSE](LICENSE).

## Data files for dashboards

Fetch these from git, not from GitHub Pages:

- Catalog: [`data/index.json`](https://raw.githubusercontent.com/udanax80/3d-Print-Library/main/data/index.json)
- Printers: [`data/printers.json`](https://raw.githubusercontent.com/udanax80/3d-Print-Library/main/data/printers.json)
- Glossary: [`data/glossary.json`](https://raw.githubusercontent.com/udanax80/3d-Print-Library/main/data/glossary.json)
- Materials: [`data/materials.json`](https://raw.githubusercontent.com/udanax80/3d-Print-Library/main/data/materials.json)
- Troubleshooting: [`data/troubleshooting.json`](https://raw.githubusercontent.com/udanax80/3d-Print-Library/main/data/troubleshooting.json)

Print projects live in [`prints/`](prints/README.md). Start at [`prints/index.json`](https://raw.githubusercontent.com/udanax80/3d-Print-Library/main/prints/index.json). The public gallery is [https://jonsprintlab.com/prints](https://jonsprintlab.com/prints).

## Build the redirect stubs

```bash
python scripts/build_redirects.py --out site
python scripts/verify_redirects.py --site site
```

The deploy workflow `.github/workflows/deploy.yml` builds that artifact and force-pushes it to `gh-pages` only when started with `workflow_dispatch`. It does not run on push to `main`. Do not overwrite `gh-pages` with `mkdocs gh-deploy`. Pull requests run `.github/workflows/check.yml`.

The old MkDocs site can still be built locally with `pip install -r requirements.txt` and `mkdocs build --strict`. That output is not what GitHub Pages publishes.
