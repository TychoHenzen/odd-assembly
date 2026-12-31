"""FieldTest aggregates its existing focused test modules."""
from test_checks_fieldtest_1 import FieldTestPart1
from test_checks_fieldtest_2 import FieldTestPart2


class FieldTest(
    FieldTestPart1,
    FieldTestPart2,
):
    """Run all field cases under the stable suite name."""
