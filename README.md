# CV Generator

YAML-driven CV pipeline that renders **8 PDF variants** (2 tracks × 2 languages × 2 styles) from a single source of content, using **xelatex** and **Jinja2**. Built to be ATS-friendly and easy to keep in sync across languages.

| Track       | Language | Style          | Output                          |
|-------------|----------|----------------|---------------------------------|
| IC          | pt-BR    | ATS-strict     | `build/cv-ic-pt-ats.pdf`        |
| IC          | pt-BR    | Premium        | `build/cv-ic-pt-premium.pdf`    |
| IC          | en-US    | ATS-strict     | `build/cv-ic-en-ats.pdf`        |
| IC          | en-US    | Premium        | `build/cv-ic-en-premium.pdf`    |
| Manager     | pt-BR    | ATS-strict     | `build/cv-manager-pt-ats.pdf`   |
| Manager     | pt-BR    | Premium        | `build/cv-manager-pt-premium.pdf` |
| Manager     | en-US    | ATS-strict     | `build/cv-manager-en-ats.pdf`   |
| Manager     | en-US    | Premium        | `build/cv-manager-en-premium.pdf` |

## Quick start

```bash
# 1. Install Python deps (PyYAML, Jinja2)
make install     # or: pip install -e .

# 2. Make sure xelatex + packages are available (see Prerequisites)
xelatex --version

# 3. Build everything
make all
```

Build a single variant:

```bash
make ic-en-ats
# or:
python3 scripts/generate.py --track ic --lang en --style ats
```

## Prerequisites

- **Python ≥ 3.9** with `PyYAML` and `Jinja2`.
- **TeX Live** (or MacTeX / MiKTeX) with `xelatex` on `PATH`. The basic scheme is enough plus a few packages:

  ```bash
  tlmgr --usermode init-usertree              # one-time
  tlmgr --usermode install enumitem titlesec parskip microtype
  ```

  Other packages used (typically bundled in `texlive-latex-recommended` / scheme-basic): `fontspec`, `xcolor`, `hyperref`, `geometry`.

## How to edit content

The pipeline reads from three YAML files in `data/`:

- **`profile.yaml`** — invariant content: name, contact, education, certifications, languages, and the list of jobs (companies, role titles, dates, tech stacks). Strings that need translation use `{ pt: "...", en: "..." }` dicts.
- **`content.ic.yaml`** — Individual-Contributor narrative: `summary`, `skills_emphasis` (ordered list), and `experience_bullets` keyed by `role.id`.
- **`content.manager.yaml`** — Manager narrative with the same structure.

### Adding a new role

1. Add a new entry under `experience` in `profile.yaml`. Give the role a stable `id` (e.g., `acme-staff-2027`).
2. Add a matching key in both `content.ic.yaml` and `content.manager.yaml` under `experience_bullets`, with `pt` and `en` lists of bullets.

### Editing one bullet

Bullets live in `content.{track}.yaml` under `experience_bullets.<role-id>.{pt,en}`. Each entry is a list of strings. Items beginning with `TODO:` are placeholders flagging where concrete metrics (MTTR, headcount, %, etc.) should be filled in before sending the CV.

### Switching the accent color (Premium template)

Edit `templates/premium/cv.tex.j2`:

```latex
\definecolor{accent}{HTML}{1F4E79}   % default: deep blue
```

## Project layout

```
cv-generator/
├── data/                       # YAML source of truth
│   ├── profile.yaml
│   ├── content.ic.yaml
│   └── content.manager.yaml
├── templates/
│   ├── ats-strict/             # Plain single-column template
│   └── premium/                # Colored headings + thin rules
├── scripts/
│   ├── generate.py             # CLI entry point
│   └── lib/                    # loader, filters, render
├── build/                      # generated PDFs (gitignored)
├── samples/                    # LinkedIn export reference
├── Makefile
├── pyproject.toml
└── README.md
```

## ATS optimization notes

The `ats-strict` template is designed to maximize text extraction by automated parsers:

- Single-column layout, no sidebar, no tables, no images, no icons.
- Standard section names (`Summary`, `Experience`, `Skills`, `Education`, `Certifications`, `Languages` and pt-BR equivalents).
- Standard fonts (Latin Modern via `fontspec` default).
- Hyperlinks render the URL as plain text (`https://...`) so extractors capture it.
- Tech stack appears inline as comma-separated values for keyword matching.
- Dates in canonical `MMM YYYY – MMM YYYY` form.

Validate any new build with:

```bash
pdftotext build/cv-ic-en-ats.pdf - | less
```

The text should flow top-to-bottom with sections in the right order, no fragmentation.

The `premium` template adds a colored accent and section rules. It is still ATS-safe (single column, no tables/icons) but is most appropriate for emailing recruiters directly. Prefer `ats-strict` for portal uploads.

## Troubleshooting

**`! LaTeX Error: File 'X.sty' not found.`** — Install with `tlmgr --usermode install X`.

**Jinja `expected token 'name'`** — A LaTeX comment in a `.tex.j2` file contains literal `((* ... *))`. Rewrite it without those characters.

**Build prints `FAIL: ...` for one variant** — Look at `build/tmp/<basename>/<basename>.log` for the xelatex error.

**Accents render incorrectly in pt-BR** — Make sure files are saved as UTF-8 and that you are using `xelatex` (not `pdflatex`).

**PDF is too long** — Trim older roles' bullets in the content YAMLs, or remove `tech_stack` entries from older positions in `profile.yaml`.

## Clean build

```bash
make clean      # remove build/
make all        # rebuild everything
```
