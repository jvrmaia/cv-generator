"""Render Jinja LaTeX templates and compile with xelatex."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from . import filters


def make_env(template_dir: Path) -> Environment:
    """Jinja environment with LaTeX-friendly delimiters.

    Conventional choice for LaTeX templates to avoid clashing with {} and %:
      blocks:    ((*  *))
      variables: (((  )))
      comments:  ((=  =))
    """
    env = Environment(
        loader=FileSystemLoader(str(template_dir)),
        block_start_string="((*",
        block_end_string="*))",
        variable_start_string="(((",
        variable_end_string=")))",
        comment_start_string="((=",
        comment_end_string="=))",
        trim_blocks=True,
        lstrip_blocks=True,
        autoescape=False,
        undefined=StrictUndefined,
        keep_trailing_newline=True,
    )
    return filters.register(env)


def render(template_dir: Path, context: dict) -> str:
    env = make_env(template_dir)
    tpl = env.get_template("cv.tex.j2")
    return tpl.render(**context)


def compile_pdf(tex_source: str, out_dir: Path, basename: str) -> Path:
    """Write .tex to a tmp build dir, run xelatex twice, return PDF path."""
    tmp_dir = out_dir / "tmp" / basename
    tmp_dir.mkdir(parents=True, exist_ok=True)
    tex_path = tmp_dir / f"{basename}.tex"
    tex_path.write_text(tex_source, encoding="utf-8")

    for pass_num in (1, 2):
        result = subprocess.run(
            [
                "xelatex",
                "-interaction=nonstopmode",
                "-halt-on-error",
                "-file-line-error",
                tex_path.name,
            ],
            cwd=tmp_dir,
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            log = (tmp_dir / f"{basename}.log")
            log_excerpt = ""
            if log.exists():
                lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
                err_idx = next(
                    (i for i, line in enumerate(lines) if line.startswith("!")),
                    None,
                )
                if err_idx is not None:
                    log_excerpt = "\n".join(lines[err_idx : err_idx + 20])
            raise RuntimeError(
                f"xelatex pass {pass_num} failed for {basename}\n"
                f"--- log excerpt ---\n{log_excerpt}\n"
                f"--- stderr ---\n{result.stderr}\n"
            )

    pdf_src = tmp_dir / f"{basename}.pdf"
    if not pdf_src.exists():
        raise RuntimeError(f"PDF not produced: {pdf_src}")
    pdf_dst = out_dir / f"{basename}.pdf"
    shutil.move(str(pdf_src), str(pdf_dst))
    return pdf_dst


def render_and_compile(template_dir: Path, context: dict, out_dir: Path, basename: str) -> Path:
    tex = render(template_dir, context)
    return compile_pdf(tex, out_dir, basename)
