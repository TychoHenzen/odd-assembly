"""Create-specific checks run on the shared fresh export."""

from checks import factory, forms


class CreateExportChecks:
    def test_the_mv_factory_needs_ten_crafts_of_each_create_form(self):
        forms_to_check = (
            "crushing wheels and millstone",
            "mechanical press and basin compacting",
            "mechanical mixer",
        )
        for form in forms_to_check:
            self.assertGreaterEqual(forms.crafts_of(self.reach, form, self.crafts), forms.MIN_CRAFTS, form)
            without_form = self.reach.solver(forms.rules_without(self.reach, form))
            self.assertFalse(without_form.reaches("gtceu:mv_robot_arm"), form)

    def test_the_existing_create_gates_still_gate_the_factory(self):
        factory_items = {*factory.MACHINES, *factory.REST}
        for form in ("sequenced assembly", "create item application"):
            without = self.reach.solver(forms.rules_without(self.reach, form))
            with self.subTest(form):
                self.assertTrue(self.lost(form), form)
                self.assertTrue(any(not without.reaches(item) for item in factory_items))
                self.assertGreater(forms.crafts_of(self.reach, form, self.crafts), 0)
