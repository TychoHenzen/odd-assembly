"""GateTest aggregates its existing focused test modules."""
from test_checks_gatetest_1 import GateTestPart1
from test_checks_gatetest_2 import GateTestPart2
from test_checks_gatetest_3 import GateTestPart3
from test_checks_gatetest_4 import GateTestPart4
from test_checks_gatetest_5 import GateTestPart5
from test_checks_gatetest_6 import GateTestPart6
from test_checks_gatetest_7 import GateTestPart7
from test_checks_gatetest_8 import GateTestPart8
from test_checks_gatetest_9 import GateTestPart9
from test_checks_gatetest_10 import GateTestPart10
from test_checks_gatetest_11 import GateTestPart11
from test_checks_gatetest_12 import GateTestPart12
from test_checks_gatetest_13 import GateTestPart13
from test_checks_gatetest_14 import GateTestPart14


class GateTest(
    GateTestPart1,
    GateTestPart2,
    GateTestPart3,
    GateTestPart4,
    GateTestPart5,
    GateTestPart6,
    GateTestPart7,
    GateTestPart8,
    GateTestPart9,
    GateTestPart10,
    GateTestPart11,
    GateTestPart12,
    GateTestPart13,
    GateTestPart14,
):
    """Run all gate cases under the stable suite name."""
