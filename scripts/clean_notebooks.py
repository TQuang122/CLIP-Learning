#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


TRANSIENT_COLAB_KEYS = {"base_uri", "height", "outputId", "referenced_widgets"}
TRANSIENT_CELL_METADATA_KEYS = {"outputId"}
WIDGET_VIEW_MIME = "application/vnd.jupyter.widget-view+json"


def clean_notebook(data: dict[str, Any]) -> bool:
    changed = False

    metadata = data.setdefault("metadata", {})
    if "widgets" in metadata:
        metadata.pop("widgets", None)
        changed = True

    for cell in data.get("cells", []):
        if cell.get("cell_type") != "code":
            continue

        if cell.get("execution_count") is not None:
            cell["execution_count"] = None
            changed = True

        outputs = cell.get("outputs", [])
        if outputs:
            cell["outputs"] = []
            changed = True

        cell_metadata = cell.get("metadata", {})
        for key in TRANSIENT_CELL_METADATA_KEYS:
            if key in cell_metadata:
                cell_metadata.pop(key, None)
                changed = True

        colab_metadata = cell_metadata.get("colab")
        if isinstance(colab_metadata, dict):
            removed_any = False
            for key in TRANSIENT_COLAB_KEYS:
                if key in colab_metadata:
                    colab_metadata.pop(key, None)
                    removed_any = True
            if removed_any:
                changed = True
            if not colab_metadata:
                cell_metadata.pop("colab", None)

        for output in outputs:
            data_block = output.get("data")
            if isinstance(data_block, dict) and WIDGET_VIEW_MIME in data_block:
                data_block.pop(WIDGET_VIEW_MIME, None)
                changed = True

    return changed


def iter_notebooks(paths: list[str]) -> list[Path]:
    notebooks: list[Path] = []
    for raw_path in paths:
        path = Path(raw_path)
        if path.is_dir():
            notebooks.extend(sorted(path.rglob("*.ipynb")))
        elif path.suffix == ".ipynb":
            notebooks.append(path)
    return notebooks


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Strip Jupyter notebook outputs and widget metadata to reduce Git diff noise."
    )
    parser.add_argument(
        "paths",
        nargs="*",
        default=["CLIP-Demo"],
        help="Notebook files or directories to clean. Defaults to CLIP-Demo/.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Report notebooks that would change without writing them.",
    )
    args = parser.parse_args()

    notebooks = iter_notebooks(args.paths)
    if not notebooks:
        print("No notebooks found.")
        return 0

    changed_paths: list[Path] = []
    for notebook_path in notebooks:
        data = json.loads(notebook_path.read_text(encoding="utf-8"))
        changed = clean_notebook(data)
        if not changed:
            continue

        changed_paths.append(notebook_path)
        if not args.check:
            notebook_path.write_text(
                json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )

    if changed_paths:
        action = "Would clean" if args.check else "Cleaned"
        for path in changed_paths:
            print(f"{action}: {path}")
        return 1 if args.check else 0

    print("All notebooks are already clean.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
