from app.constants import time_limit_for_day
from app.services.penalty import day_should_continue


def test_a_day_continues_when_mistakes_are_within_the_limit():
    assert day_should_continue(0, 1) is True
    assert day_should_continue(1, 1) is True
    assert day_should_continue(2, 1) is False


def test_the_clock_drops_quickly_then_eases_off():
    assert [time_limit_for_day(day) for day in range(1, 5)] == [120, 90, 60, 40]
    later = [time_limit_for_day(day) for day in range(4, 41)]
    assert later == sorted(later, reverse=True)
    assert 36 <= time_limit_for_day(5) <= 39
    assert time_limit_for_day(10) >= 30
    assert time_limit_for_day(20) >= 20
    assert time_limit_for_day(200) == 12
