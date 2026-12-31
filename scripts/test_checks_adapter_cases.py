"""AdapterTest aggregates its existing focused test modules."""
from test_checks_adaptertest_1 import AdapterTestPart1
from test_checks_adaptertest_2 import AdapterTestPart2
from test_checks_adaptertest_3 import AdapterTestPart3
from test_checks_adaptertest_4 import AdapterTestPart4
from test_checks_adaptertest_5 import AdapterTestPart5
from test_checks_adaptertest_6 import AdapterTestPart6
from test_checks_adaptertest_7 import AdapterTestPart7


class AdapterTest(
    AdapterTestPart1,
    AdapterTestPart2,
    AdapterTestPart3,
    AdapterTestPart4,
    AdapterTestPart5,
    AdapterTestPart6,
    AdapterTestPart7,
):
    """Run all adapter cases under the stable suite name."""
