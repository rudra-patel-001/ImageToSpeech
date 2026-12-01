"""Tests for selecting image files and running the pipeline."""

import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from ocr import main as run_pipeline
from step1_ocr import select_image


class SelectImageTests(unittest.TestCase):
    def test_opens_picker_and_returns_selected_image(self):
        with tempfile.TemporaryDirectory() as directory:
            image_path = Path(directory) / "sample.png"
            image_path.touch()

            with patch("tkinter.Tk") as tk, patch(
                "tkinter.filedialog.askopenfilename",
                return_value=str(image_path),
            ) as file_picker:
                selected = select_image(None)

            self.assertEqual(selected, image_path)
            file_picker.assert_called_once()
            tk.return_value.destroy.assert_called_once()

    def test_cancelled_picker_stops_processing(self):
        with patch("tkinter.Tk") as tk, patch(
            "tkinter.filedialog.askopenfilename",
            return_value="",
        ):
            with self.assertRaisesRegex(SystemExit, "OCR cancelled"):
                select_image(None)

        tk.return_value.destroy.assert_called_once()

    def test_pipeline_prints_and_replaces_current_outputs(self):
        with tempfile.TemporaryDirectory() as directory:
            output_dir = Path(directory)
            normalized_path = output_dir / "normalized_text.txt"
            speech_path = output_dir / "speech.wav"
            (output_dir / "ocr_result.txt").write_text("stale text", encoding="utf-8")
            normalized_path.write_text("stale speech", encoding="utf-8")
            terminal = io.StringIO()

            with patch("ocr.OUTPUT_DIR", output_dir), patch(
                "ocr.NORMALIZED_OUTPUT", normalized_path
            ), patch("ocr.SPEECH_OUTPUT", speech_path), patch(
                "ocr.speak"
            ) as speak, redirect_stdout(terminal):
                run_pipeline(["--text", r"{\bf a x}^{2}+{\bf b x}+{\bf c}=0"])

            expected = "a times x squared plus b times x plus c equals zero"
            self.assertEqual(
                (output_dir / "ocr_result.txt").read_text(encoding="utf-8"),
                r"{\bf a x}^{2}+{\bf b x}+{\bf c}=0",
            )
            self.assertEqual(normalized_path.read_text(encoding="utf-8"), expected)
            speak.assert_called_once_with(expected, speech_path, None, None, "edge")
            self.assertIn("1) OCR TEXT", terminal.getvalue())
            self.assertIn("2) NORMALIZED TEXT", terminal.getvalue())
            self.assertIn(expected, terminal.getvalue())
            self.assertIn("3) SPEECH AUDIO", terminal.getvalue())

    def test_pipeline_sends_spoken_trig_names_to_tts(self):
        with tempfile.TemporaryDirectory() as directory:
            output_dir = Path(directory)
            normalized_path = output_dir / "normalized_text.txt"
            speech_path = output_dir / "speech.wav"

            with patch("ocr.OUTPUT_DIR", output_dir), patch(
                "ocr.NORMALIZED_OUTPUT", normalized_path
            ), patch("ocr.SPEECH_OUTPUT", speech_path), patch(
                "ocr.speak"
            ) as speak:
                run_pipeline(["--text", r"$\sin(x)+\cos^2(x)$"])

            expected = "sine of x plus cosine squared of x"
            self.assertEqual(normalized_path.read_text(encoding="utf-8"), expected)
            speak.assert_called_once_with(expected, speech_path, None, None, "edge")

    def test_pipeline_allows_online_engine_and_reports_its_output_path(self):
        with tempfile.TemporaryDirectory() as directory:
            output_dir = Path(directory)
            normalized_path = output_dir / "normalized_text.txt"
            speech_path = output_dir / "speech.wav"
            saved_path = str(output_dir / "speech.mp3")
            terminal = io.StringIO()

            with patch("ocr.OUTPUT_DIR", output_dir), patch(
                "ocr.NORMALIZED_OUTPUT", normalized_path
            ), patch("ocr.SPEECH_OUTPUT", speech_path), patch(
                "ocr.speak", return_value=saved_path
            ) as speak, redirect_stdout(terminal):
                run_pipeline(["--text", "Hello", "--engine", "edge"])

            speak.assert_called_once_with("Hello", speech_path, None, None, "edge")
            self.assertIn(f"Saved to: {saved_path}", terminal.getvalue())


if __name__ == "__main__":
    unittest.main()
