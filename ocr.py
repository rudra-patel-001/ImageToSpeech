"""Image-to-speech pipeline entrypoint.

Implementation is split across:
- step1_ocr.py
- step2_normalization.py
- step3_tts.py
"""

import argparse
from pathlib import Path

from config import AppPaths
from step1_ocr import blocks_to_text, recognize_image, save_ocr_outputs, select_image
from step2_normalization import normalize_for_speech
from step3_tts import speak


PATHS = AppPaths.default()
BASE_DIR = PATHS.base_dir
OUTPUT_DIR = PATHS.output_dir
NORMALIZED_OUTPUT = PATHS.normalized_text
SPEECH_OUTPUT = PATHS.speech


def main(argv=None):
    import sys

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="Image/text to normalized speech.")
    inputs = parser.add_mutually_exclusive_group()
    inputs.add_argument("image", nargs="?", help="Image path; opens a picker when omitted.")
    inputs.add_argument("--text", help="Use text directly instead of an image.")
    inputs.add_argument("--text-file", type=Path, help="Read input text from a UTF-8 file.")
    parser.add_argument("--ocr-only", action="store_true", help="Skip normalization and speech.")
    parser.add_argument("--voice", help="Optional part of an installed voice name.")
    parser.add_argument("--rate", type=int, help="Speech speed in words per minute.")
    parser.add_argument(
        "--engine",
        choices=["pyttsx3", "edge"],
        default="edge",
        help="Speech engine: edge (default) requires internet; pyttsx3 works offline with an installed Hindi voice.",
    )
    args = parser.parse_args(argv)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    blocks = []
    if args.text is not None:
        raw_text = args.text
    elif args.text_file is not None:
        raw_text = args.text_file.read_text(encoding="utf-8")
    else:
        image_path = select_image(args.image)
        blocks = recognize_image(image_path)
        if not blocks:
            raise RuntimeError("No text or formulas detected.")
        raw_text = blocks_to_text(blocks)

    if not raw_text.strip():
        raise RuntimeError("No text was provided or detected.")

    print("\n1) OCR TEXT\n" + "-" * 40)
    print(raw_text)
    save_ocr_outputs(OUTPUT_DIR, raw_text, blocks)
    if args.ocr_only:
        return

    normalized = normalize_for_speech(raw_text)
    if not normalized:
        raise RuntimeError("No text remained after normalization.")
    NORMALIZED_OUTPUT.write_text(normalized, encoding="utf-8")
    print("\n2) NORMALIZED TEXT\n" + "-" * 40)
    print(normalized)
    saved_audio = speak(normalized, SPEECH_OUTPUT, args.voice, args.rate, args.engine)
    print("\n3) SPEECH AUDIO\n" + "-" * 40)
    print(f"Saved to: {saved_audio}")


if __name__ == "__main__":
    main()
