import tempfile
import unittest
from pathlib import Path

from prepare import DATA, metta, native, translate
from kb_profile import parse, shape, statements, tokenize


class PatrickTranslationTest(unittest.TestCase):
    def test_variables_are_shared_within_each_rule_only(self):
        rules = list(statements(DATA.read_text()))[:10]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "rules.metta"
            translate(rules, "patrick", "rules", path)
            definition, *_ = parse(tokenize(path.read_text()))

        quote, sentences = definition[2]
        self.assertEqual(quote, "quote")
        previous = set()
        for sentence, (_, label, formula, tv) in zip(sentences, rules, strict=True):
            _, (actual, value), stamp = sentence
            self.assertEqual(shape(actual, {}), shape(native(formula, "patrick"), {}))
            self.assertEqual(stamp, [label])
            self.assertEqual(value, ["stv", *tv[1:]])
            variables = {v for v in tokenize(metta(actual)) if v.startswith("$")}
            self.assertTrue(previous.isdisjoint(variables))
            previous.update(variables)


if __name__ == "__main__":
    unittest.main()
