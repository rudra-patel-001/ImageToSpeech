"""Step 2: convert OCR text and LaTeX formulas into spoken words."""

import re


NUMBERS = {
    0: "zero", 1: "one", 2: "two", 3: "three", 4: "four",
    5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine",
    10: "ten", 11: "eleven", 12: "twelve", 13: "thirteen",
    14: "fourteen", 15: "fifteen", 16: "sixteen",
    17: "seventeen", 18: "eighteen", 19: "nineteen", 20: "twenty",
}
TENS = {
    20: "twenty", 30: "thirty", 40: "forty", 50: "fifty",
    60: "sixty", 70: "seventy", 80: "eighty", 90: "ninety",
}
LATEX_WORDS = {
    "pm": "plus or minus", "mp": "minus or plus",
    "times": "times", "cdot": "times", "div": "divided by",
    "le": "less than or equal to", "leq": "less than or equal to",
    "ge": "greater than or equal to", "geq": "greater than or equal to",
    "neq": "not equal to", "ne": "not equal to",
    "approx": "approximately equal to", "infty": "infinity",
    "alpha": "alpha", "beta": "beta", "gamma": "gamma", "delta": "delta",
    "theta": "theta", "pi": "pi", "sigma": "sigma", "lambda": "lambda",
    "sum": "sum", "int": "integral",
}
SYMBOL_WORDS = {
    "±": "plus or minus", "×": "times", "÷": "divided by",
    "−": "minus", "≤": "less than or equal to",
    "≥": "greater than or equal to", "≠": "not equal to",
    "≈": "approximately equal to", "∞": "infinity", "√": "square root of",
    "α": "alpha", "β": "beta", "γ": "gamma", "δ": "delta",
    "θ": "theta", "λ": "lambda", "μ": "mu", "π": "pi", "σ": "sigma",
}
TRIG_FUNCTIONS = {
    "sin": "sine", "cos": "cosine", "tan": "tangent",
    "cot": "cotangent", "sec": "secant", "csc": "cosecant",
    "sinh": "hyperbolic sine", "cosh": "hyperbolic cosine",
    "tanh": "hyperbolic tangent", "arcsin": "inverse sine",
    "arccos": "inverse cosine", "arctan": "inverse tangent",
}
STYLE_COMMANDS = {
    "bf", "it", "rm", "cal", "left", "right", "displaystyle",
    "textstyle", "quad", "qquad", "limits",
}


def _read_argument(source, index):
    while index < len(source) and source[index].isspace():
        index += 1
    if index >= len(source):
        return "", index
    if source[index] == "{":
        depth = 1
        end = index + 1
        while end < len(source) and depth:
            if source[end] == "{":
                depth += 1
            elif source[end] == "}":
                depth -= 1
            end += 1
        if depth:
            raise ValueError("Unclosed group in OCR formula.")
        return source[index + 1:end - 1], end
    if source[index] == "\\":
        match = re.match(r"\\([A-Za-z]+|.)", source[index:])
        return match.group(0), index + len(match.group(0))
    return source[index], index + 1


def _number_words(value):
    number = int(value)
    if number in NUMBERS:
        return NUMBERS[number]
    if number < 100:
        tens, ones = divmod(number, 10)
        return TENS[tens] if not ones else f"{TENS[tens]} {NUMBERS[ones]}"
    return " ".join(NUMBERS[int(digit)] for digit in value)


def _read_function_argument(source, index):
    while index < len(source) and source[index].isspace():
        index += 1

    power = None
    if index < len(source) and source[index] == "^":
        power, index = _read_argument(source, index + 1)
        while index < len(source) and source[index].isspace():
            index += 1
    elif index < len(source) and source[index] in {"²", "³"}:
        power = "2" if source[index] == "²" else "3"
        index += 1
        while index < len(source) and source[index].isspace():
            index += 1

    if index < len(source) and source[index] == "(":
        depth = 1
        end = index + 1
        while end < len(source) and depth:
            if source[end] == "(":
                depth += 1
            elif source[end] == ")":
                depth -= 1
            end += 1
        if depth:
            return None, power, index
        argument = source[index + 1:end - 1]
        index = end
    elif index < len(source) and source[index] == "\\":
        argument, index = _read_argument(source, index)
    elif index < len(source) and source[index] == "{":
        argument, index = _read_argument(source, index)
    elif index < len(source) and source[index] in "0123456789":
        start = index
        number = re.match(r"\d+", source[index:])
        index += len(number.group(0))
        if index < len(source) and source[index].isalpha():
            while index < len(source) and source[index].isalpha():
                index += 1
        argument = source[start:index]
    elif index < len(source) and source[index].isalpha():
        argument, index = source[index], index + 1
    else:
        return None, power, index

    return argument, power, index


def _spoken_function(name, source, index):
    argument, power, next_index = _read_function_argument(source, index)
    spoken_name = TRIG_FUNCTIONS.get(name, name)
    if power is not None:
        if power.strip() == "-1":
            spoken_name = "inverse " + TRIG_FUNCTIONS.get(name, spoken_name)
        elif power.strip() == "2":
            spoken_name += " squared"
        elif power.strip() == "3":
            spoken_name += " cubed"
        else:
            spoken_name += f" to the power of {_formula_words(power)}"
    if argument is None:
        return spoken_name, index
    return f"{spoken_name} of {_formula_words(argument)}", next_index


def _formula_words(source):
    source = re.sub(r"\\(?:\(|\[|\)|\])", "", source)
    words = []
    previous_kind = None
    index = 0

    def add(word, kind=None):
        nonlocal previous_kind
        if word:
            words.append(word)
            previous_kind = kind

    while index < len(source):
        char = source[index]

        if char.isspace():
            if previous_kind in {"number", "variable"}:
                next_index = index
                while next_index < len(source) and source[next_index].isspace():
                    next_index += 1
                if next_index < len(source) and source[next_index].isalpha():
                    add("times", "operator")
            index += 1
            continue

        if char in "{}$":
            index += 1
            continue

        if char == "\\":
            match = re.match(r"\\([A-Za-z]+|.)", source[index:])
            command = match.group(1)
            index += len(match.group(0))

            if command in TRIG_FUNCTIONS:
                spoken, index = _spoken_function(command, source, index)
                add(spoken, "variable")
            elif command in {"frac", "dfrac", "tfrac"}:
                numerator, index = _read_argument(source, index)
                denominator, index = _read_argument(source, index)
                add(f"{_formula_words(numerator)} all over {_formula_words(denominator)}")
            elif command == "sqrt":
                degree = None
                if index < len(source) and source[index] == "[":
                    close = source.find("]", index + 1)
                    if close == -1:
                        raise ValueError("Unclosed root degree in OCR formula.")
                    degree = source[index + 1:close]
                    index = close + 1
                radicand, index = _read_argument(source, index)
                if degree in {None, "2"}:
                    root = "the square root"
                elif degree == "3":
                    root = "the cube root"
                else:
                    root = f"the {_formula_words(degree)} root"
                add(f"{root} of {_formula_words(radicand)}")
            elif command == "operatorname":
                argument, index = _read_argument(source, index)
                function = re.sub(r"\s+", "", argument).lower()
                if function in TRIG_FUNCTIONS:
                    spoken, index = _spoken_function(function, source, index)
                    add(spoken, "variable")
                else:
                    add(_formula_words(argument))
            elif command in {"text", "mathrm", "mathbf", "boldsymbol"}:
                argument, index = _read_argument(source, index)
                add(_formula_words(argument))
            elif command in STYLE_COMMANDS or command in {",", ";", "!", " "}:
                if command not in STYLE_COMMANDS and previous_kind in {"number", "variable"}:
                    next_index = index
                    while next_index < len(source) and source[next_index].isspace():
                        next_index += 1
                    if next_index < len(source) and source[next_index].isalpha():
                        add("times", "operator")
            elif command in {"(", ")", "[", "]"}:
                add({"(": "open parenthesis", ")": "close parenthesis",
                     "[": "open bracket", "]": "close bracket"}[command], "operator")
            else:
                word = LATEX_WORDS.get(command, command)
                kind = "variable" if command in LATEX_WORDS else "operator"
                add(word, kind)
            continue

        if char in "^_":
            exponent, index = _read_argument(source, index + 1)
            spoken = _formula_words(exponent)
            if char == "^" and spoken == "two":
                add("squared")
            elif char == "^" and spoken == "three":
                add("cubed")
            elif char == "^":
                add(f"to the power of {spoken}")
            else:
                add(f"subscript {spoken}")
            continue

        if char in "0123456789":
            match = re.match(r"\d+", source[index:])
            number = match.group(0)
            index += len(number)
            add(_number_words(number), "number")
            if index < len(source) and source[index].isalpha():
                add("times", "operator")
            continue

        if char.isalpha():
            function_match = re.match(
                r"(arcsin|arccos|arctan|sinh|cosh|tanh|sin|cos|tan|cot|sec|csc)(?![A-Za-z])",
                source[index:],
            )
            if function_match:
                name = function_match.group(1)
                spoken, index = _spoken_function(name, source, index + len(name))
                add(spoken, "variable")
                continue
            if char in SYMBOL_WORDS:
                add(SYMBOL_WORDS[char], "variable")
                index += 1
                continue
            if previous_kind == "variable":
                add("times", "operator")
            add(char, "variable")
            index += 1
            continue

        operators = {
            "+": "plus", "-": "minus", "−": "minus", "=": "equals",
            "*": "times", "/": "divided by", "<": "less than",
            ">": "greater than", "(": "open parenthesis",
            ")": "close parenthesis", "[": "open bracket",
            "]": "close bracket", ",": "comma", ".": "point",
        }
        add(SYMBOL_WORDS.get(char, operators.get(char, char)), "operator")
        index += 1

    return re.sub(r"\s+", " ", " ".join(words)).strip()


def normalize_for_speech(text):
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return ""
    has_trig_function = re.search(
        r"\b(?:arcsin|arccos|arctan|sinh|cosh|tanh|sin|cos|tan|cot|sec|csc)(?![A-Za-z])",
        text,
    )
    if not has_trig_function and not re.search(
        r"\\[A-Za-z]+|[=+\-*/^_<>±×÷−≤≥≠≈∞√]", text
    ):
        return text
    return _formula_words(text)


def main():
    """Run text normalization as a standalone stage."""
    import argparse
    import sys
    from pathlib import Path

    parser = argparse.ArgumentParser(description="Step 2: convert text/LaTeX to spoken words.")
    input_group = parser.add_mutually_exclusive_group()
    input_group.add_argument("text", nargs="?", help="Text or LaTeX to normalize.")
    input_group.add_argument("--text-file", type=Path, help="Read input text from a UTF-8 file.")
    parser.add_argument("--output", type=Path, help="Optional output text file.")
    args = parser.parse_args()

    if args.text_file:
        text = args.text_file.read_text(encoding="utf-8")
    elif args.text:
        text = args.text
    else:
        text = sys.stdin.read()

    normalized = normalize_for_speech(text)
    if not normalized:
        raise RuntimeError("No text remained after normalization.")
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(normalized, encoding="utf-8")
    print(normalized)


if __name__ == "__main__":
    main()
