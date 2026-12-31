"""ShopTest aggregates its existing focused test modules."""
from test_checks_shoptest_1 import ShopTestPart1
from test_checks_shoptest_2 import ShopTestPart2
from test_checks_shoptest_3 import ShopTestPart3
from test_checks_shoptest_4 import ShopTestPart4


class ShopTest(
    ShopTestPart1,
    ShopTestPart2,
    ShopTestPart3,
    ShopTestPart4,
):
    """Run all shop cases under the stable suite name."""
