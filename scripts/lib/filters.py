"""Jinja filters for LaTeX-safe rendering and localized date formatting."""
from __future__ import annotations

_LATEX_ESCAPES = {
    "\\": r"\textbackslash{}",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
    "&": r"\&",
    "%": r"\%",
    "$": r"\$",
    "#": r"\#",
    "_": r"\_",
    "{": r"\{",
    "}": r"\}",
}

_MONTHS = {
    "en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
           "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
    "pt": ["jan", "fev", "mar", "abr", "mai", "jun",
           "jul", "ago", "set", "out", "nov", "dez"],
}

_PRESENT = {"en": "Present", "pt": "Atual"}


def latex_escape(value) -> str:
    if value is None:
        return ""
    s = str(value)
    out = []
    for ch in s:
        out.append(_LATEX_ESCAPES.get(ch, ch))
    return "".join(out)


def fmt_date(value, lang: str = "en") -> str:
    """Format YYYY or YYYY-MM string into 'MMM YYYY' (or 'YYYY' if year only)."""
    if value is None:
        return _PRESENT.get(lang, "Present")
    s = str(value).strip()
    if not s:
        return ""
    parts = s.split("-")
    year = parts[0]
    if len(parts) == 1:
        return year
    month_idx = int(parts[1]) - 1
    month = _MONTHS.get(lang, _MONTHS["en"])[month_idx]
    return f"{month} {year}"


def date_range(start, end, lang: str = "en") -> str:
    return f"{fmt_date(start, lang)} – {fmt_date(end, lang)}"


def join_csv(items, sep: str = ", ") -> str:
    if not items:
        return ""
    return sep.join(str(x) for x in items)


def register(env):
    env.filters["latex_escape"] = latex_escape
    env.filters["fmt_date"] = fmt_date
    env.filters["date_range"] = date_range
    env.filters["join_csv"] = join_csv
    return env
