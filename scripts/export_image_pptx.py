#!/usr/bin/env python3
"""Build a visually faithful image-based PPTX from approved PPTD page renders."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import List, Optional, Sequence

from export_pptx import (
    ExportError,
    find_manifest,
    patch_transitions,
    run_command,
    verify_output,
    yaml,
)


def ensure_python_pptx():
    try:
        from pptx import Presentation
        from pptx.util import Inches

        return Presentation, Inches
    except ImportError:
        process = run_command(
            [sys.executable, "-m", "pip", "install", "--user", "python-pptx"],
            timeout=300,
        )
        if process.returncode != 0:
            raise ExportError(f"failed to install python-pptx:\n{process.stdout[-3000:]}")
        from pptx import Presentation
        from pptx.util import Inches

        return Presentation, Inches


def page_sort_key(path: Path):
    try:
        return (0, int(path.stem))
    except ValueError:
        return (1, path.name)


def find_page_images(directory: Path) -> List[Path]:
    images = [
        path
        for path in directory.iterdir()
        if path.is_file() and path.suffix.lower() in {".png", ".jpg", ".jpeg"}
    ]
    return sorted(images, key=page_sort_key)


def render_images(manifest: Path, output: Path) -> Path:
    script = Path(__file__).with_name("export_images.py")
    try:
        process = subprocess.run(
            [
                sys.executable,
                str(script),
                str(manifest),
                "--output",
                str(output),
                "--force",
            ],
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=600,
        )
    except subprocess.TimeoutExpired as exc:
        output_text = exc.stdout or ""
        raise ExportError(
            f"page image export timed out after 600 seconds:\n{output_text[-4000:]}"
        ) from exc
    if process.returncode != 0:
        raise ExportError(f"page image export failed:\n{process.stdout[-4000:]}")
    return output / "pages"


def build_pptx(manifest: Path, images_dir: Path, output: Path, force: bool) -> dict:
    Presentation, Inches = ensure_python_pptx()
    document = yaml.safe_load(manifest.read_text(encoding="utf-8"))
    expected_pages = len(document.get("pages") or [])
    images = find_page_images(images_dir)
    if not images:
        raise ExportError(f"no page images found in {images_dir}")
    if expected_pages and len(images) != expected_pages:
        raise ExportError(
            f"page-image count mismatch: manifest={expected_pages}, images={len(images)}"
        )
    if output.exists() and not force:
        raise ExportError(f"output already exists (pass --force): {output}")

    presentation = Presentation()
    presentation.slide_width = Inches(13.333333)
    presentation.slide_height = Inches(7.5)
    presentation.core_properties.title = str(document.get("title") or manifest.stem)
    blank = presentation.slide_layouts[6]
    for image in images:
        slide = presentation.slides.add_slide(blank)
        slide.shapes.add_picture(
            str(image),
            0,
            0,
            width=presentation.slide_width,
            height=presentation.slide_height,
        )

    output.parent.mkdir(parents=True, exist_ok=True)
    presentation.save(output)
    transition_count = patch_transitions(output, "fade")
    summary = verify_output(output, "fade", False)
    summary.update(
        {
            "output": str(output),
            "transitionPatchedSlides": transition_count,
            "compatibilityExport": True,
            "editableElements": False,
        }
    )
    return summary


def parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build an image-based compatibility PPTX from approved PPTD renders."
    )
    parser.add_argument("input", type=Path, help="PPTD manifest or project directory")
    parser.add_argument("--images-dir", type=Path, help="Approved rendered page images")
    parser.add_argument("--output", "-o", required=True, type=Path)
    parser.add_argument("--force", action="store_true")
    return parser.parse_args(argv)


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = parse_args(argv)
    manifest = find_manifest(args.input)
    try:
        if args.images_dir:
            summary = build_pptx(
                manifest,
                args.images_dir.expanduser().resolve(),
                args.output.expanduser().resolve(),
                args.force,
            )
        else:
            with tempfile.TemporaryDirectory(prefix="open-kimi-ppt-compat-") as name:
                images_dir = render_images(manifest, Path(name))
                summary = build_pptx(
                    manifest,
                    images_dir,
                    args.output.expanduser().resolve(),
                    args.force,
                )
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0
    except (ExportError, OSError, ValueError) as exc:
        print(f"open-kimi-ppt compatibility export failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
