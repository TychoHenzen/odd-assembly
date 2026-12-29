"""Tests that the Create recipes make and use each MV mechanism core."""
import unittest

import form_scripts
from checks import forms
from form_fixtures import script


class CreateFormScriptsTest(unittest.TestCase):
    def test_create_makes_the_mv_mechanism_core_with_each_gated_mechanic(self):
        text = script("create.js")
        recipes = {
            "crushing wheels and millstone": {"create:crushing", "create:milling"},
            "mechanical press and basin compacting": {"create:compacting", "create:pressing"},
            "mechanical mixer": {"create:mixing"},
        }
        outputs = {"create:crushing": "mv_grit", "create:milling": "mv_grit",
                   "create:compacting": "mv_compacted_core", "create:pressing": "mv_pressed_core",
                   "create:mixing": "mv_blended_core"}
        statements = list(form_scripts.statements(text))
        for form, kinds in recipes.items():
            self.assertEqual(forms.FORMS[form], kinds)
            for kind in kinds:
                self.assertTrue(any(f"type: '{kind}'" in statement and form_scripts.makes(statement, outputs[kind])
                                    for statement in statements), kind)
        mechanism = text.split("const mechanism =", 1)[1].split("mechanism('lv'", 1)[0]
        self.assertIn("odd:mv_blended_core", mechanism)
