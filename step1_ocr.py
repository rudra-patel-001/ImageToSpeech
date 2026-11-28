"""Step 1: image selection and OCR."""

import json
from pathlib import Path


SUPPORTED_FORMATS = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".webp"}


def select_image(image_argument=None):
    if image_argument:
        image_path = Path(image_argument).expanduser()
        if not image_path.is_absolute():
            image_path = Path.cwd() / image_path
    else:
        import tkinter as tk
        from tkinter import filedialog

        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        try:
            selected = filedialog.askopenfilename(
                parent=root,
                title="Choose an image for OCR",
                filetypes=[
                    ("Image files", "*.png *.jpg *.jpeg *.bmp *.tif *.tiff *.webp"),
                    ("All files", "*.*"),
                ],
            )
        finally:
            root.destroy()
        if not selected:
            raise SystemExit("No image selected. OCR cancelled.")
        image_path = Path(selected)

    if not image_path.is_file():
        raise FileNotFoundError(f"Image not found: {image_path}")
    if image_path.suffix.lower() not in SUPPORTED_FORMATS:
        raise ValueError("Supported images: PNG, JPG, JPEG, BMP, TIFF and WEBP.")
    return image_path


def recognize_image(image_path):
    try:
        from pix2text import Pix2Text
    except ModuleNotFoundError as error:
        if error.name != "pix2text":
            raise
        raise RuntimeError(
            "Pix2Text is required for OCR. Install dependencies with "
            "'python -m pip install -r requirements.txt'."
        ) from error

    print("\nLoading OCR model...")
    pix2text = Pix2Text.from_config(device="cpu")
    return pix2text.recognize_text_formula(str(image_path), return_text=False)


def blocks_to_text(blocks):
    content = []
    for block in blocks:
        text = str(block.get("text", "")).strip()
        if not text:
            continue
        block_type = block.get("type")
        if block_type == "isolated":
            content.append(f"$$\n{text}\n$$")
        elif block_type == "embedding":
            content.append(f"${text}$")
        else:
            content.append(text)
    return "\n".join(content)


def save_ocr_outputs(output_dir, raw_text, blocks):
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "ocr_result.txt").write_text(raw_text, encoding="utf-8")

    structured = [
        {
            "type": block.get("type", "unknown"),
            "text": str(block.get("text", "")).strip(),
            "confidence": float(block["score"]) if block.get("score") is not None else None,
            "line_number": block.get("line_number"),
        }
        for block in blocks
        if str(block.get("text", "")).strip()
    ]
    (output_dir / "ocr_structured.json").write_text(
        json.dumps(structured, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def main():
    """Run OCR as a standalone stage."""
    import argparse

    parser = argparse.ArgumentParser(description="Step 1: extract text and formulas from an image.")
    parser.add_argument("image", nargs="?", help="Image path; opens a file picker when omitted.")
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent / "output")
    args = parser.parse_args()

    image_path = select_image(args.image)
    blocks = recognize_image(image_path)
    if not blocks:
        raise RuntimeError("No text or formulas detected.")
    raw_text = blocks_to_text(blocks)
    save_ocr_outputs(args.output, raw_text, blocks)
    print(raw_text)
    print(f"\nOCR saved to: {args.output}")


if __name__ == "__main__":
    main()
