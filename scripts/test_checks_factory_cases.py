"""FactoryTest aggregates its existing focused test modules."""
from test_checks_factorytest_1 import FactoryTestPart1
from test_checks_factorytest_2 import FactoryTestPart2


class FactoryTest(
    FactoryTestPart1,
    FactoryTestPart2,
):
    """Run all factory cases under the stable suite name."""
