"""Step 3: spoken Hindi/Hinglish text -> audio file, slow and clear.

Two engines:
  pyttsx3  (default) works offline but needs a Hindi voice installed in the OS.
  edge     (--engine edge) needs internet and `pip install edge-tts`, but the
           Hindi voice sounds much more natural.
"""

DEFAULT_RATE = 100            # pyttsx3 words per minute (normal speech is ~180-200)
DEFAULT_EDGE_VOICE = "hi-IN-SwaraNeural"   # female; "hi-IN-MadhurNeural" is male
DEFAULT_EDGE_RATE = -20       # percent, -20 means 20% slower than normal

HINDI_VOICE_HINTS = ("hindi", "hiin", "hi-in", "hi_in", "hemant", "kalpana", "lekha")

NO_HINDI_VOICE_MESSAGE = (
    "No Hindi voice is installed, so Hindi text cannot be spoken.\n"
    "Windows: Settings > Time & language > Speech > Add voices > Hindi.\n"
    "Then run this script with --list-voices to confirm it appears.\n"
    "Or use the online engine instead:  --engine edge"
)


def find_hindi_voice(voices):
    for voice in voices:
        languages = " ".join(str(item) for item in (getattr(voice, "languages", None) or []))
        description = f"{voice.name} {voice.id} {languages}".lower()
        if any(hint in description for hint in HINDI_VOICE_HINTS):
            return voice
    return None


def _speak_offline(text, audio_path, voice_name, rate):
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
    voices = engine.getProperty("voices")
    if voice_name:
        voice = next(
            (item for item in voices if voice_name.casefold() in item.name.casefold()),
            None,
        )
        if voice is None:
            available = ", ".join(item.name for item in voices)
            raise ValueError(
                f"Voice '{voice_name}' was not found. Available voices: {available}"
            )
    else:
        voice = find_hindi_voice(voices)
        if voice is None:
            raise RuntimeError(NO_HINDI_VOICE_MESSAGE)
    engine.setProperty("voice", voice.id)
    engine.setProperty("rate", DEFAULT_RATE if rate is None else rate)

    audio_path = str(audio_path)
    engine.save_to_file(text, audio_path)
    engine.runAndWait()
    return audio_path


def _speak_edge(text, audio_path, voice_name, rate):
    try:
        import edge_tts
    except ModuleNotFoundError as error:
        if error.name != "edge_tts":
            raise
        raise RuntimeError(
            "edge-tts is required for --engine edge. Install it with "
            "'python -m pip install edge-tts'."
        ) from error
    import asyncio
    from pathlib import Path

    percent = DEFAULT_EDGE_RATE if rate is None else rate
    audio_path = Path(audio_path).with_suffix(".mp3")  # edge-tts writes MP3
    communicate = edge_tts.Communicate(
        text, voice_name or DEFAULT_EDGE_VOICE, rate=f"{percent:+d}%")
    asyncio.run(communicate.save(str(audio_path)))
    return str(audio_path)


def speak(text, audio_path, voice_name=None, rate=None, engine="pyttsx3"):
    """Save `text` as audio and return the real output path."""
    if engine == "edge":
        return _speak_edge(text, audio_path, voice_name, rate)
    return _speak_offline(text, audio_path, voice_name, rate)


def list_voices():
    import pyttsx3

    for voice in pyttsx3.init().getProperty("voices"):
        print(f"{voice.name}  |  {voice.id}")


def main():
    """Generate audio as a standalone stage."""
    import argparse
    import sys
    from pathlib import Path

    if hasattr(sys.stdout, "reconfigure"):  # Hindi text needs UTF-8 on Windows
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="Step 3: synthesize Hindi speech into an audio file.")
    input_group = parser.add_mutually_exclusive_group()
    input_group.add_argument("text", nargs="?", help="Text to speak.")
    input_group.add_argument("--text-file", type=Path, help="Read text from a UTF-8 file.")
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent / "output" / "speech.wav")
    parser.add_argument("--engine", choices=["pyttsx3", "edge"], default="pyttsx3")
    parser.add_argument("--voice", help="pyttsx3: part of an installed voice name. edge: full name, e.g. hi-IN-MadhurNeural.")
    parser.add_argument("--rate", type=int,
                        help=f"pyttsx3: words per minute (default {DEFAULT_RATE}, lower = slower). "
                             f"edge: percent change (default {DEFAULT_EDGE_RATE}, e.g. -45 = slower).")
    parser.add_argument("--list-voices", action="store_true", help="Show installed pyttsx3 voices and exit.")
    args = parser.parse_args()

    if args.list_voices:
        list_voices()
        return

    if args.text_file:
        text = args.text_file.read_text(encoding="utf-8")
    elif args.text:
        text = args.text
    else:
        text = sys.stdin.read()
    if not text.strip():
        raise RuntimeError("No text was provided.")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    saved = speak(text.strip(), args.output, args.voice, args.rate, args.engine)
    print(f"Saved to: {saved}")


if __name__ == "__main__":
    main()