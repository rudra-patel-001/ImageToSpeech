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

    def test_speaks_ocr_determinant_matrix_by_rows(self):
        formula = (
            r"$$ \left| \begin{matrix} {\mathbf{x}_{1}} & {\mathbf{y}_{1}} & {1} \\ "
            r"{\mathbf{x}_{2}} & {\mathbf{y}_{2}} & {1} \\ "
            r"{\mathbf{x}_{3}} & {\mathbf{y}_{3}} & {1} \end{matrix} \right|=0 $$"
        )

        self.assertEqual(
            normalize_for_speech(formula, style="english"),
            "three by three matrix determinant; "
            "first row parameters: x one, y one, one; "
            "second row parameters: x two, y two, one; "
            "third row parameters: x three, y three, one equals zero",
        )

        spoken = normalize_for_speech(formula)
        self.assertIn("थ्री बाय थ्री मैट्रिक्स डिटरमिनेंट", spoken)
        self.assertIn("फर्स्ट रो पैरामीटर्स", spoken)
        self.assertNotIn("सबस्क्रिप्ट", spoken)

    def test_speaks_two_by_two_matrix_dimensions(self):
        formula = r"\begin{matrix} a & b \\ c & d \end{matrix}"

        self.assertEqual(
            normalize_for_speech(formula, style="english"),
            "two by two matrix; first row parameters: a, b; "
            "second row parameters: c, d",
        )

    def test_speaks_centroid_coordinates_without_subscript_or_fraction_labels(self):
        formula = (
            r"\frac{x_{1}+x_{2}+x_{3}}{3}, "
            r"\frac{y_{1}+y_{2}+y_{3}}{3}"
        )

        self.assertEqual(
            normalize_for_speech(formula, style="english"),
            "x one plus x two plus x three divided by three comma "
            "y one plus y two plus y three divided by three",
        )

        spoken = normalize_for_speech(formula)
        self.assertNotIn("सबस्क्रिप्ट", spoken)
        self.assertNotIn("फ्रैक्शन", spoken)

    def test_speaks_multiplication_as_multiplied_by(self):
        examples = (
            (r"a \times b", "a multiplied by b"),
            (r"a \cdot b", "a multiplied by b"),
            ("a × b", "a multiplied by b"),
            ("a*b", "a multiplied by b"),
        )
        for formula, expected in examples:
            with self.subTest(formula=formula):
                self.assertEqual(normalize_for_speech(formula, style="english"), expected)

        spoken = normalize_for_speech(r"a \times b")
        self.assertIn("मल्टिप्लाइड बाय", spoken)
        self.assertNotIn("टाइम्स", spoken)


if __name__ == "__main__":
    unittest.main()
