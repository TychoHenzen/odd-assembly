"""GeneratorTest aggregates its existing focused test modules."""
from test_checks_generatortest_1 import GeneratorTestPart1
from test_checks_generatortest_2 import GeneratorTestPart2
from test_checks_generatortest_3 import GeneratorTestPart3
from test_checks_generatortest_4 import GeneratorTestPart4
from test_checks_generatortest_5 import GeneratorTestPart5


class GeneratorTest(
    GeneratorTestPart1,
    GeneratorTestPart2,
    GeneratorTestPart3,
    GeneratorTestPart4,
    GeneratorTestPart5,
):
    """Run all generator cases under the stable suite name."""
