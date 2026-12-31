"""ReferenceTest aggregates its existing focused test modules."""
from test_checks_referencetest_1 import ReferenceTestPart1
from test_checks_referencetest_2 import ReferenceTestPart2
from test_checks_referencetest_3 import ReferenceTestPart3
from test_checks_referencetest_4 import ReferenceTestPart4
from test_checks_referencetest_5 import ReferenceTestPart5
from test_checks_referencetest_6 import ReferenceTestPart6
from test_checks_referencetest_7 import ReferenceTestPart7
from test_checks_referencetest_8 import ReferenceTestPart8
from test_checks_referencetest_9 import ReferenceTestPart9
from test_checks_referencetest_10 import ReferenceTestPart10
from test_checks_referencetest_11 import ReferenceTestPart11
from test_checks_referencetest_12 import ReferenceTestPart12


class ReferenceTest(
    ReferenceTestPart1,
    ReferenceTestPart2,
    ReferenceTestPart3,
    ReferenceTestPart4,
    ReferenceTestPart5,
    ReferenceTestPart6,
    ReferenceTestPart7,
    ReferenceTestPart8,
    ReferenceTestPart9,
    ReferenceTestPart10,
    ReferenceTestPart11,
    ReferenceTestPart12,
):
    """Run all reference cases under the stable suite name."""
