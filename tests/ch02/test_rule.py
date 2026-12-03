"""The rule, with no database and no adapter in sight."""

from examples.ch02.core.stock import can_reserve

# region: test
def test_the_rule_without_a_database():
    assert can_reserve(10, 0, 10) is False
    assert can_reserve(10, 0, 9) is True
# endregion
