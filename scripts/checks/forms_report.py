"""Console reports for crafting forms."""
from checks.forms import FORMS, GREGTECH_MACHINES, MACHINE_FORMS, crafts_of


def print_form_crafts(reach, crafts):
    """Print the crafts of each form that the factory takes."""
    print("Crafts of each form of crafting (scripts/checks/forms.py):")
    for form in (*FORMS, *GREGTECH_MACHINES, *MACHINE_FORMS):
        print(f"  {form}: {crafts_of(reach, form, crafts):.0f} crafts")
