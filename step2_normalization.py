"""Step 2: OCR text + LaTeX -> easy Hinglish speech (compact version)."""
import re

# ---------------------------------------------------------------- data ----
ONES = ("zero one two three four five six seven eight nine ten eleven twelve thirteen "
        "fourteen fifteen sixteen seventeen eighteen nineteen").split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
LE, GE = "less than or equal to", "greater than or equal to"

TRIG = dict(zip(
    "sin cos tan cot sec csc sinh cosh tanh arcsin arccos arctan".split(),
    ["sine", "cosine", "tangent", "cotangent", "secant", "cosecant",
     "hyperbolic sine", "hyperbolic cosine", "hyperbolic tangent",
     "inverse sine", "inverse cosine", "inverse tangent"]))
TRIG_NAMES = "|".join(sorted(TRIG, key=len, reverse=True))
LATEX_WORDS = {
    "pm": "plus or minus", "mp": "minus or plus", "times": "multiplied by",
    "cdot": "multiplied by", "div": "divided by",
    "le": LE, "leq": LE, "ge": GE, "geq": GE, "neq": "not equal to", "ne": "not equal to",
    "approx": "approximately equal to", "infty": "infinity", "ln": "natural log",
    "to": "tends to", "rightarrow": "tends to", "cdots": "dot dot dot", "ldots": "dot dot dot", "dots": "dot dot dot",
    "in": "is an element of", "notin": "is not an element of", "cup": "union",
    "cap": "intersection", "subset": "is a subset of", "subseteq": "is a subset of or equal to",
    "forall": "for all", "exists": "there exists", "Rightarrow": "implies", "implies": "implies",
    "Leftrightarrow": "if and only if", "iff": "if and only if", "perp": "is perpendicular to",
    "parallel": "is parallel to", "propto": "is proportional to", "circ": "degrees", "%": "percent",
}
ACCENT = {"vec": "vector {}", "overrightarrow": "vector {}", "overline": "bar {}",
          "bar": "bar {}", "hat": "{} hat", "tilde": "{} tilde"}
MATHBB = {"R": "real numbers", "N": "natural numbers", "Z": "integers",
          "Q": "rational numbers", "C": "complex numbers"}
SYMBOLS = {  # unicode symbols + plain operators
    "±": "plus or minus", "×": "multiplied by", "÷": "divided by", "−": "minus", "≤": LE, "≥": GE,
    "≠": "not equal to", "≈": "approximately equal to", "∞": "infinity", "√": "square root of",
    "+": "plus", "-": "minus", "=": "equals", "*": "multiplied by", "/": "divided by",
    "<": "less than", ">": "greater than", ",": "comma", ".": "point",
    "(": "open parenthesis", ")": "close parenthesis", "[": "open bracket",
    "]": "close bracket", "{": "open curly bracket", "}": "close curly bracket",
    "!": "factorial", "'": "prime", "°": "degrees", "%": "percent",
}
GREEK = dict(zip("αβγδθλμπσ", "alpha beta gamma delta theta lambda mu pi sigma".split()))
STYLE = set("bf it rm cal left right displaystyle textstyle quad qquad limits".split()) | set(",;! ")
BIG = {"int": "integral", "sum": "sum", "prod": "product"}
MATRIX = "matrix pmatrix bmatrix Bmatrix vmatrix Vmatrix array".split()
ENVS = "|".join(MATRIX)

# English word -> Devanagari (spoken by the Hindi voice)
HI = dict(p.split("=") for p in """
zero=ज़ीरो one=वन two=टू three=थ्री four=फोर five=फाइव six=सिक्स seven=सेवन eight=एट nine=नाइन
ten=टेन eleven=इलेवन twelve=ट्वेल्व thirteen=थर्टीन fourteen=फोर्टीन fifteen=फिफ्टीन
sixteen=सिक्स्टीन seventeen=सेवेंटीन eighteen=एटीन nineteen=नाइनटीन twenty=ट्वेंटी thirty=थर्टी
forty=फोर्टी fifty=फिफ्टी sixty=सिक्स्टी seventy=सेवेंटी eighty=एटी ninety=नाइंटी
hundred=हंड्रेड thousand=थाउज़ेंड plus=प्लस minus=माइनस times=मल्टिप्लाइड~बाय multiplied=मल्टिप्लाइड squared=स्क्वायर cubed=क्यूब
subscript=सबस्क्रिप्ट square=स्क्वायर cube=क्यूब root=रूट of=ऑफ the=द point=पॉइंट comma=कॉमा
or=ऑर to=टू from=फ्रॉम as=एज़ end=एंड fraction=फ्रैक्शन power=पावर tends=टेंड्स open=ओपन
close=क्लोज़ bracket=ब्रैकेट curly=कर्ली dot=डॉट part=पार्ट percent=परसेंट sine=साइन cosine=कॉस
tangent=टैन cotangent=कॉट secant=सेक cosecant=कोसेक inverse=इन्वर्स hyperbolic=हाइपरबोलिक
infinity=इन्फिनिटी integral=इंटीग्रल sum=सम product=प्रोडक्ट determinant=डिटरमिनेंट matrix=मैट्रिक्स
row=रो first=फर्स्ट second=सेकंड third=थर्ड parameters=पैरामीटर्स limit=लिमिट natural=नैचुरल
log=लॉग prime=प्राइम pi=पाई alpha=अल्फा beta=बीटा gamma=गामा delta=डेल्टा theta=थीटा sigma=सिग्मा
lambda=लैम्ब्डा mu=म्यू phi=फाई omega=ओमेगा epsilon=एप्सिलॉन rho=रो tau=टाउ
divided=डिवाइडेड approximately=अप्रॉक्सिमेटली not=नॉट
element=एलिमेंट union=यूनियन intersection=इंटरसेक्शन subset=सबसेट there=देयर exists=एग्ज़िस्ट्स
implies=इम्प्लाइज़ partial=पार्शियल nabla=नाबला angle=एंगल triangle=ट्राइएंगल degrees=डिग्री
therefore=देयरफोर because=बिकॉज़ modulus=मॉड्यूलस factorial=फैक्टोरियल vector=वेक्टर bar=बार
base=बेस choose=चूज़ perpendicular=परपेंडिकुलर parallel=पैरेलल proportional=प्रोपोर्शनल only=ओनली
hat=हैट tilde=टिल्डा rational=रेशनल integers=इंटीजर्स complex=कॉम्प्लेक्स
use=यूज़ using=यूज़िंग substitution=सब्स्टीट्यूशन show=शो that=दैट prove=प्रूव find=फाइंड
evaluate=इवैल्यूएट solve=सॉल्व hence=हेंस deduce=डिड्यूस given=गिवन determine=डिटरमिन
calculate=कैलकुलेट simplify=सिम्प्लिफाई express=एक्सप्रेस differentiate=डिफरेंशिएट
integrate=इंटीग्रेट derivative=डेरिवेटिव value=वैल्यू values=वैल्यूज़ equation=इक्वेशन
expression=एक्सप्रेशन function=फंक्शन number=नंबर numbers=नंबर्स real=रियल exact=एग्ज़ैक्ट
answer=आंसर terms=टर्म्स in=इन is=इज़ are=आर where=व्हेयर when=व्हेन if=इफ then=दैन for=फॉर
all=ऑल and=एंड with=विद by=बाय a=ए an=एन be=बी at=एट on=ऑन that's=दैट्स whole=होल also=ऑल्सो
positive=पॉज़िटिव negative=नेगेटिव greater=ग्रेटर less=लेस than=दैन equal=इक्वल
""".split())
LETTERS = dict(zip("abcdefghijklmnopqrstuvwxyz", (
    "ए बी सी डी ई एफ जी एच आई जे के एल एम एन ओ पी क्यू आर एस टी यू वी डब्ल्यू एक्स वाई ज़ेड").split()))

# multi-word phrases are glued with "~" (= no pause inside); built from HI automatically
PHRASE_OVERRIDE = {
    "open parenthesis": "ओपन~ब्रैकेट", "close parenthesis": "क्लोज़~ब्रैकेट",
    "open bracket": "ओपन~स्क्वेयर~ब्रैकेट", "close bracket": "क्लोज़~स्क्वेयर~ब्रैकेट",
    "equals": "इक्वल~टू",
}
PHRASES = ["plus or minus", "minus or plus", LE, GE, "not equal to", "approximately equal to",
           "to the power of", "end of root", "end fraction", "square root of", "cube root of",
           "divided by", "multiplied by", "open curly bracket", "close curly bracket",
           "less than", "greater than",
           "tends to", "natural log", *PHRASE_OVERRIDE]
PHR = {p: PHRASE_OVERRIDE.get(p) or "~".join(HI[w] for w in p.split()) for p in PHRASES}
PHRASE_RE = re.compile(r"\b(?:" + "|".join(sorted(PHR, key=len, reverse=True)) + r")\b|[A-Za-z']+")
PAUSE = {"प्लस", "माइनस", "इक्वल~टू", "डिवाइडेड~बाय",
         "फ्रैक्शन", "एंड~फ्रैक्शन", "एंड~ऑफ~रूट"}
PROSE_SYMBOLS = {"=": " equals ", "+": " plus ", "<": " less than ", ">": " greater than ",
                 "×": " multiplied by ", "÷": " divided by ", "%": " percent "}


# ------------------------------------------------------ English -> Hinglish ----
def _swap(m):
    w = m.group()
    low = w.lower()
    return PHR.get(w) or HI.get(low) or (LETTERS.get(low) if len(low) == 1 else None) or w


def to_hinglish(spoken):
    spoken = PHRASE_RE.sub(_swap, spoken)
    out = " ".join(f", {t}," if t in PAUSE else t for t in spoken.split())
    out = re.sub(r"(\s*,\s*)+", ", ", out).replace("~", " ")
    return re.sub(r"\s+", " ", out).strip(" ,")


# ------------------------------------------------------ LaTeX -> English ----
SPACE, CMD, DIGITS = re.compile(r"\s*"), re.compile(r"\\([A-Za-z]+|.)", re.S), re.compile(r"\d+")
TRIG_AT = re.compile(rf"({TRIG_NAMES})(?![A-Za-z])")


def skip(s, i):
    return SPACE.match(s, i).end()


def group(s, i, o, c):
    """s[i] == o -> (inside, index after the matching c) or None if unbalanced."""
    depth = 0
    for j in range(i, len(s)):
        depth += (s[j] == o) - (s[j] == c)
        if not depth:
            return s[i + 1:j], j + 1


def arg(s, i):
    """Read one LaTeX argument: {group}, \\command or a single char."""
    i = skip(s, i)
    if i >= len(s):
        return "", i
    if s[i] == "{":
        g = group(s, i, "{", "}")
        if g is None:
            raise ValueError("Unclosed group in OCR formula.")
        return g
    if s[i] == "\\":
        m = CMD.match(s, i)
        return m.group(), m.end()
    return s[i], i + 1


def num_words(s):
    n = int(s)
    if (len(s) > 1 and s[0] == "0") or n >= 10 ** 6:
        return " ".join(ONES[int(d)] for d in s)
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10] + (f" {ONES[n % 10]}" if n % 10 else "")
    div, name = (1000, "thousand") if n >= 1000 else (100, "hundred")
    q, r = divmod(n, div)
    return f"{num_words(str(q))} {name}" + (f" {num_words(str(r))}" if r else "")


def func_arg(s, i):
    """After sin/cos/...: optional ^power, then the argument -> (arg|None, power|None, next_i)."""
    i, power = skip(s, i), None
    if s[i:i + 1] == "^":
        power, i = arg(s, i + 1)
        i = skip(s, i)
    elif s[i:i + 1] in ("²", "³"):
        power, i = ("2" if s[i] == "²" else "3"), skip(s, i + 1)
    c = s[i:i + 1]
    if c == "(":
        g = group(s, i, "(", ")")
        return (g[0], power, g[1]) if g else (None, power, i)
    if c and c in "{\\":
        a, i = arg(s, i)
        return a, power, i
    m = re.compile(r"\d+[A-Za-z]*|[A-Za-z]").match(s, i)
    return (m.group(), power, m.end()) if m else (None, power, i)


def spoken_func(name, s, i):
    a, power, i = func_arg(s, i)
    n = TRIG.get(name, name)
    if power is not None:
        p = power.strip()
        n = {"-1": "inverse " + n, "2": n + " squared", "3": n + " cubed"}.get(
            p, f"{n} to the power of {words(p)}")
    return (f"{n} of {words(a)}" if a is not None else n), i


def limits(s, i):
    """Optional _lower / ^upper after \\int, \\sum, \\lim."""
    lo = up = None
    for _ in range(2):
        j = skip(s, i)
        if s[j:j + 1] not in ("_", "^"):
            break
        a, i2 = arg(s, j + 1)
        lo, up, i = (a, up, i2) if s[j] == "_" else (lo, a, i2)
    return lo, up, i


def matrix(src, i, env, start):
    j = skip(src, i)
    if env == "array" and src[j:j + 1] == "{":  # column spec like {cc}
        i = arg(src, j)[1]
    end = re.compile(rf"\\end\s*\{{\s*{env}\s*\}}").search(src, i)
    if not end:
        raise ValueError(f"Unclosed {env} environment in OCR formula.")
    rows = [[re.sub(r"\bsubscript\s+", "", words(c.strip())) for c in r.split("&")]
            for r in re.split(r"\\\\(?:\s*\[[^\]]*\])?", src[i:end.start()])]
    rows = [r for r in ([c for c in row if c] for row in rows) if r]
    det = env in ("vmatrix", "Vmatrix") or re.search(r"\\left\s*\|\s*$", src[:start])
    dims = (f"{num_words(str(len(rows)))} by {num_words(str(len(rows[0])))} "
            if rows and len({len(r) for r in rows}) == 1 else "")
    label = dims + "matrix" + (" determinant" if det else "")
    names = ["first", "second", "third"]
    body = "; ".join(
        f"{names[n] if n < 3 else 'row ' + num_words(str(n + 1))} row parameters: {', '.join(r)}"
        for n, r in enumerate(rows))
    return (f"{label}; {body}" if rows else label), end.end()


def words(src):
    src = re.sub(r"\\[()\[\]]", "", src)
    out, i, bars = [], 0, False
    while i < len(src):
        c = src[i]
        if c.isspace() or c in "{}$":
            i += 1

        elif c == "\\" and (m := CMD.match(src, i)):
            cmd, start, i = m.group(1), i, m.end()
            if cmd == "begin":
                env, j = arg(src, i)
                if env.strip() in MATRIX:
                    text, i = matrix(src, j, env.strip(), start)
                    out.append(text)
                else:
                    out.append("begin")
            elif cmd == "left" and (m := re.compile(rf"\s*\|(?=\s*\\begin\{{(?:{ENVS})\}})").match(src, i)):
                i = m.end()
            elif (cmd == "right" and (m := re.compile(r"\s*\|").match(src, i))
                  and re.search(rf"\\end\s*\{{(?:{ENVS})\}}\s*$", src[:start])):
                i = m.end()
            elif cmd in TRIG:
                text, i = spoken_func(cmd, src, i)
                out.append(text)
            elif cmd in ("frac", "dfrac", "tfrac"):
                a, i = arg(src, i)
                b, i = arg(src, i)
                top, bot = words(a), words(b)
                big = len(top.split()) > 2 or len(bot.split()) > 2
                out.append(f"fraction {top} divided by {bot} end fraction" if big
                           else f"{top} divided by {bot}")
            elif cmd == "sqrt":
                deg = None
                if src[i:i + 1] == "[":
                    close = src.find("]", i + 1)
                    if close < 0:
                        raise ValueError("Unclosed root degree in OCR formula.")
                    deg, i = src[i + 1:close], close + 1
                rad, i = arg(src, i)
                inside = words(rad)
                root = {None: "square root", "2": "square root", "3": "cube root"}.get(deg) \
                    or f"{words(deg)} root"
                out.append(f"{root} {inside}" if len(inside.split()) <= 1
                           else f"{root} of {inside} end of root")
            elif cmd in BIG:
                lo, up, i = limits(src, i)
                out.append(f"{BIG[cmd]} from {words(lo)} to {words(up)}"
                           if lo is not None and up is not None else BIG[cmd])
            elif cmd == "lim":
                lo, _, i = limits(src, i)
                out.append("limit" if lo is None else f"limit as {words(lo)}")
            elif cmd == "operatorname":
                a, i = arg(src, i)
                name = re.sub(r"\s+", "", a).lower()
                if name in TRIG:
                    text, i = spoken_func(name, src, i)
                    out.append(text)
                else:
                    out.append(words(a))
            elif cmd == "text":
                a, i = arg(src, i)
                out.append(a.strip())
            elif cmd in ("mathrm", "mathbf", "boldsymbol", "mathcal", "mathit"):
                a, i = arg(src, i)
                out.append(words(a))
            elif cmd == "mathbb":
                a, i = arg(src, i)
                out.append(MATHBB.get(a.strip(), words(a)))
            elif cmd in ACCENT:
                a, i = arg(src, i)
                out.append(ACCENT[cmd].format(words(a)))
            elif cmd == "binom":
                a, i = arg(src, i)
                b, i = arg(src, i)
                out.append(f"{words(a)} choose {words(b)}")
            elif cmd == "log" and src[skip(src, i):][:1] == "_":
                b, i = arg(src, skip(src, i) + 1)
                out.append(f"log base {words(b)} of")
            elif cmd in STYLE:
                pass
            elif cmd in tuple("()[]{}"):
                out.append(SYMBOLS[cmd])
            else:
                out.append(LATEX_WORDS.get(cmd, cmd))

        elif c == "|":  # |x| -> modulus of x end of modulus
            out.append("end of modulus" if bars else "modulus of")
            bars, i = not bars, i + 1

        elif c in "^_":
            e, i = arg(src, i + 1)
            sp = words(e)
            out.append(f"subscript {sp}" if c == "_"
                       else {"two": "squared", "three": "cubed", "degrees": "degrees"}.get(sp, f"to the power of {sp}"))

        elif c in "²³":
            out.append("squared" if c == "²" else "cubed")
            i += 1

        elif "0" <= c <= "9":
            n = DIGITS.match(src, i).group()
            after_point = i >= 2 and src[i - 1] == "." and src[i - 2].isdigit()
            i += len(n)
            out.append(" ".join(ONES[int(d)] for d in n) if after_point else num_words(n))  # 3.14

        elif c.isalpha():
            if m := TRIG_AT.match(src, i):
                text, i = spoken_func(m.group(1), src, m.end())
                out.append(text)
            else:
                out.append(GREEK.get(c, c))  # letters read one by one: "2ac" -> two a c
                i += 1

        else:
            out.append(SYMBOLS.get(c, c))
            i += 1

    return re.sub(r"\s+", " ", " ".join(filter(None, out))).strip()


# ------------------------------------------------ prose / maths splitting ----
DELIM = re.compile(r"(\$\$.+?\$\$|\$.+?\$|\\\(.+?\\\)|\\\[.+?\\\])", re.S)
TRIG_WORD = rf"\b(?:{TRIG_NAMES})\b"


def looks_like_math(line):
    if "\\" in line:
        return True
    if not (re.search(r"[=+*/^_<>±×÷−≤≥≠≈∞√²³]|\s-\s", line) or re.search(TRIG_WORD, line)):
        return False
    cleaned = re.sub(rf"\b(?:{TRIG_NAMES}|log|ln|lim)\b", "", line)
    return len(re.findall(r"[A-Za-z]{3,}", cleaned)) < 2


def segments(text):
    for n, piece in enumerate(DELIM.split(text)):
        if n % 2:  # delimited math: $$..$$, $..$, \(..\), \[..\]
            k = 2 if piece[:2] == "$$" or piece[0] == "\\" else 1
            yield "math", piece[k:-k].strip()
        else:
            for line in piece.splitlines():
                if line.strip(" ,.;"):
                    yield ("math" if looks_like_math(line) else "prose"), line


def prose_words(text, style):
    text = re.sub(r"^\s*\(([A-Za-z]|\d+|[ivxIVX]+)\)\s*", r"part \1 ", text)
    if style != "hinglish":
        return " ".join(text.split())
    text = re.sub(r"[=+<>×÷%]", lambda m: PROSE_SYMBOLS[m.group()], text)
    text = re.sub(r"\d+", lambda m: f" {num_words(m.group())} ", text)
    return to_hinglish(text)


def normalize_for_speech(text, style="hinglish"):
    parts = []
    for kind, seg in segments(text.strip()):
        if kind == "math":
            spoken = words(seg)
            spoken = to_hinglish(spoken) if style == "hinglish" else spoken
        else:
            spoken = prose_words(seg, style)
        if spoken:
            parts.append(spoken)
    r = re.sub(r"\s+", " ", ", ".join(parts))
    r = re.sub(r"\s*([,.])(?:\s*[,.])+", r"\1", r)
    r = re.sub(r"\s+([,.])", r"\1", r)
    return r.strip(" ,")


def main():
    import argparse
    import sys
    from pathlib import Path

    if hasattr(sys.stdout, "reconfigure"):  # Hindi text needs UTF-8 on Windows
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Step 2: convert text/LaTeX to spoken words.")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("text", nargs="?", help="Text or LaTeX to normalize.")
    g.add_argument("--text-file", type=Path, help="Read input text from a UTF-8 file.")
    ap.add_argument("--output", type=Path, help="Optional output text file.")
    ap.add_argument("--style", choices=["hinglish", "english"], default="hinglish")
    a = ap.parse_args()

    text = (a.text_file.read_text(encoding="utf-8") if a.text_file
            else a.text if a.text else sys.stdin.read())
    result = normalize_for_speech(text, a.style)
    if not result:
        raise RuntimeError("No text remained after normalization.")
    if a.output:
        a.output.parent.mkdir(parents=True, exist_ok=True)
        a.output.write_text(result, encoding="utf-8")
    print(result)


if __name__ == "__main__":
    main()