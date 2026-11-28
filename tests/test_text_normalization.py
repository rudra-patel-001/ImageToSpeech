"""Tests for text and formula normalization."""

import unittest

from step2_normalization import normalize_for_speech


class NormalizeForSpeechTests(unittest.TestCase):
    def test_normalizes_quadratic_formula(self):
        formula = r"x={\frac{-b \pm{\sqrt{b^{2}-4 a c}}} {2 a}}"

        self.assertEqual(
            normalize_for_speech(formula),
            "x equals minus b plus or minus the square root of b squared "
            "minus four times a times c all over two times a",
        )

    def test_keeps_plain_text_readable(self):
        self.assertEqual(
            normalize_for_speech("Read the next paragraph aloud."),
            "Read the next paragraph aloud.",
        )

    def test_ignores_latex_bold_formatting(self):
        formula = r"{\bf a x}^{2}+{\bf b x}+{\bf c}=0"

        self.assertEqual(
            normalize_for_speech(formula),
            "a times x squared plus b times x plus c equals zero",
        )

    def test_ignores_latex_spacing_commands(self):
        self.assertEqual(normalize_for_speech(r"x=1\,y"), "x equals one times y")

    def test_normalizes_latest_ocr_formula(self):
        formula = (
            r"$$ {\bf a x}^{2}+{\bf b x}+{\bf c}=0 "
            r"\ ( {\bf a} \neq0 ) , \, {\bf x}="
            r"{\frac{-b \pm{\sqrt{b^{2}-4 a c}}} {2 a}} $$"
        )

        self.assertEqual(
            normalize_for_speech(formula),
            "a times x squared plus b times x plus c equals zero "
            "open parenthesis a not equal to zero close parenthesis comma "
            "x equals minus b plus or minus the square root of b squared "
            "minus four times a times c all over two times a",
        )

    def test_speaks_latex_trigonometric_functions_naturally(self):
        examples = {
            r"$\sin(x)$": "sine of x",
            r"$\cos^2(x)$": "cosine squared of x",
            r"$\tan(\theta)$": "tangent of theta",
            r"$\arcsin(x)$": "inverse sine of x",
            r"$\sin^{-1}(x)$": "inverse sine of x",
        }
        for formula, expected in examples.items():
            with self.subTest(formula=formula):
                self.assertEqual(normalize_for_speech(formula), expected)

    def test_speaks_plain_trigonometric_function_naturally(self):
        examples = {
            "sin": "sine",
            "sin x": "sine of x",
            "cos 2x": "cosine of two times x",
            "sin(x) + cos(x)": "sine of x plus cosine of x",
            "y = sin x": "y equals sine of x",
        }
        for formula, expected in examples.items():
            with self.subTest(formula=formula):
                self.assertEqual(normalize_for_speech(formula), expected)

    def test_normalizes_spaced_operatorname_from_ocr(self):
        examples = (
            r"\operatorname{s i n}^{2} \theta+\operatorname{c o s}^{2} \theta=1",
            "sin\u00b2 \u03b8 + cos\u00b2 \u03b8 = 1",
        )
        for formula in examples:
            with self.subTest(formula=formula):
                self.assertEqual(
                    normalize_for_speech(formula),
                    "sine squared of theta plus cosine squared of theta equals one",
                )


if __name__ == "__main__":
    unittest.main()
