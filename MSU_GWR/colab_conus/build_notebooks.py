"""Build the Colab notebooks (*.ipynb) from their percent-format sources in src/ (the .py files are what to edit).

    python build_notebooks.py

A cell starts at a line "# %%"; "# %% [markdown]" starts a markdown cell whose lines lose their leading "# ".
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def cells_of(text):
    cells, kind, buf = [], None, []

    def flush():
        if kind is None:
            return
        while buf and not buf[-1].strip():
            buf.pop()
        src = [ln[2:] if kind == "markdown" and ln.startswith("# ") else ("" if kind == "markdown" and ln == "#" else ln)
               for ln in buf]
        cell = {"cell_type": kind, "metadata": {}, "source": "\n".join(src).splitlines(keepends=True)}
        if kind == "code":
            cell.update(execution_count=None, outputs=[])
        cells.append(cell)

    for line in text.splitlines():
        if line.startswith("# %%"):
            flush()
            kind, buf = ("markdown" if "[markdown]" in line else "code"), []
        elif kind is not None:
            buf.append(line)
    flush()
    return cells


def build_all():
    for src in sorted((HERE / "src").glob("*.py")):
        nb = {"cells": cells_of(src.read_text(encoding="utf-8")),
              "metadata": {"colab": {"provenance": []}, "kernelspec": {"name": "python3", "display_name": "Python 3"},
                           "language_info": {"name": "python"}},
              "nbformat": 4, "nbformat_minor": 0}
        out = HERE / (src.stem + ".ipynb")
        out.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"{out.name}: {len(nb['cells'])} cells")


if __name__ == "__main__":
    build_all()
