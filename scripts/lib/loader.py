"""Load YAML data and resolve bilingual fields for the chosen language."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

LANG_KEYS = {"pt", "en"}


def _resolve_lang(obj: Any, lang: str) -> Any:
    """Walk obj recursively. A dict whose keys are a subset of LANG_KEYS
    is treated as a translation dict and collapsed to obj[lang]."""
    if isinstance(obj, dict):
        if obj and set(obj.keys()) <= LANG_KEYS:
            return obj.get(lang, obj.get("en", ""))
        return {k: _resolve_lang(v, lang) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_resolve_lang(v, lang) for v in obj]
    return obj


def _read_yaml(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def load(data_dir: Path, track: str, lang: str) -> dict:
    """Load profile + content for a track, resolve bilingual strings to lang.

    Returns a context dict suitable for Jinja rendering with:
        - profile: name, title, location, contact, experience[], education[],
                   certifications[], languages[]. content.{track}.yaml may
                   override profile.title for track-specific positioning.
        - summary: localized string
        - skills: list (from content.skills_emphasis)
        - experience_bullets: dict keyed by role.id, value = list of bullets
        - track, lang: the requested track/lang for template-level conditionals
    """
    if track not in {"ic", "manager"}:
        raise ValueError(f"Unknown track: {track}")
    if lang not in {"pt", "en"}:
        raise ValueError(f"Unknown lang: {lang}")

    profile = _read_yaml(data_dir / "profile.yaml")
    content = _read_yaml(data_dir / f"content.{track}.yaml")

    profile = _resolve_lang(profile, lang)
    content = _resolve_lang(content, lang)
    if content.get("title"):
        profile["title"] = content["title"]

    return {
        "profile": profile,
        "summary": content.get("summary", ""),
        "skills": content.get("skills_emphasis", []),
        "experience_bullets": content.get("experience_bullets", {}),
        "track": track,
        "lang": lang,
    }
