# ruff: noqa: F401,F811
from test_checks_shared import gen_fields, os, unittest


class FieldTestPart1(unittest.TestCase):
    def test_the_generated_files_are_up_to_date(self):
        for path, text in gen_fields.files().items():
            with self.subTest(path), open(os.path.join(gen_fields.ROOT, path), newline="") as file:
                self.assertEqual(file.read(), text, "run scripts/gen_fields.py")

    def test_every_mark_has_a_block(self):
        for name, field in gen_fields.FIELDS.items():
            marks = set("".join(row for layer in field["layers"] for row in layer)) - {"-"}
            self.assertEqual(marks, set(field["blocks"]), name)
