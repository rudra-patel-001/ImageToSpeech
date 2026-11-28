"""Step 3: text-to-speech WAV output."""


def speak(text, audio_path, voice_name=None, rate=None):
    try:
        import pyttsx3
    except ModuleNotFoundError as error:
        if error.name != "pyttsx3":
            raise
        raise RuntimeError(
            "pyttsx3 is required for speech output. Install dependencies with "
            "'python -m pip install -r requirements.txt'."
        ) from error

    engine = pyttsx3.init()
    if voice_name:
        voice = next(
            (
                item
                for item in engine.getProperty("voices")
                if voice_name.casefold() in item.name.casefold()
            ),
            None,
        )
        if voice is None:
            available = ", ".join(item.name for item in engine.getProperty("voices"))
            raise ValueError(
                f"Voice '{voice_name}' was not found. Available voices: {available}"
            )
        engine.setProperty("voice", voice.id)
    if rate is not None:
        engine.setProperty("rate", rate)

    audio_path = str(audio_path)
    engine.save_to_file(text, audio_path)
    engine.runAndWait()


def main():
    """Generate WAV audio as a standalone stage."""
    import argparse
    import sys
    from pathlib import Path

    parser = argparse.ArgumentParser(description="Step 3: synthesize speech into a WAV file.")
    input_group = parser.add_mutually_exclusive_group()
    input_group.add_argument("text", nargs="?", help="Text to speak.")
    input_group.add_argument("--text-file", type=Path, help="Read text from a UTF-8 file.")
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent / "output" / "speech.wav")
    parser.add_argument("--voice", help="Optional part of an installed voice name.")
    parser.add_argument("--rate", type=int, help="Speech speed in words per minute.")
    args = parser.parse_args()

    if args.text_file:
        text = args.text_file.read_text(encoding="utf-8")
    elif args.text:
        text = args.text
    else:
        text = sys.stdin.read()
    if not text.strip():
        raise RuntimeError("No text was provided.")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    speak(text.strip(), args.output, args.voice, args.rate)
    print(f"Saved to: {args.output}")


if __name__ == "__main__":
    main()
