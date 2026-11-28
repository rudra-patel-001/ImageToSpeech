# Image to Speech

The implementation is split into three focused modules:

- `step1_ocr.py`: image selection, OCR, and OCR output files
- `step2_normalization.py`: LaTeX/text-to-speech-word normalization
- `step3_tts.py`: pyttsx3 voice configuration and WAV generation

`ocr.py` is the pipeline entrypoint that runs all three steps. Run it from the project root to choose an image:

```powershell
.\.venv\Scripts\python.exe .\ocr.py
```

## Project structure

```text
ocr.py                 Complete pipeline entrypoint
config.py              Shared paths and constants
step1_ocr.py           Image selection and OCR
step2_normalization.py Text and LaTeX normalization
step3_tts.py           Text-to-speech WAV generation
tests/                 Automated unit tests
output/                Generated stage and final files
```

## Run individual stages

```powershell
python .\step1_ocr.py "C:\path\image.png"
python .\step2_normalization.py --text-file .\output\ocr_result.txt --output .\output\normalized_text.txt
python .\step3_tts.py --text-file .\output\normalized_text.txt --output .\output\speech.wav
```

The selected image and each stage's result are printed in the terminal. Outputs are saved in `output\`. Common trigonometric formulas are spoken naturally, for example `\sin(x)` as “sine of x” and `\cos^2(x)` as “cosine squared of x”.

`ocr.py` opens a file picker when run without an image path. Supported formats: PNG, JPG, JPEG, BMP, TIFF, and WEBP. Use `--ocr-only` to stop after OCR, `--voice` to select an installed voice, or `--rate` to change speech speed.

To process plain text instead of an image, pass it to Step 1:

```powershell
.\.venv\Scripts\python.exe .\ocr.py --text "Read this aloud."
```

Install dependencies from the project root when setting up the environment:

```powershell
.\.venv\Scripts\python.exe -m pip install -r .\requirements.txt
```

Run the normalization tests with:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```
