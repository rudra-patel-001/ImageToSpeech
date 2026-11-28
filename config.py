"""Project-wide paths and application constants."""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class AppPaths:
    base_dir: Path
    output_dir: Path
    ocr_text: Path
    ocr_structured: Path
    normalized_text: Path
    speech: Path

    @classmethod
    def default(cls) -> "AppPaths":
        base_dir = Path(__file__).resolve().parent
        output_dir = base_dir / "output"
        return cls(
            base_dir=base_dir,
            output_dir=output_dir,
            ocr_text=output_dir / "ocr_result.txt",
            ocr_structured=output_dir / "ocr_structured.json",
            normalized_text=output_dir / "normalized_text.txt",
            speech=output_dir / "speech.wav",
        )
