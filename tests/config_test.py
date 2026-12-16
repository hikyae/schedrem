import pytest
from pydantic import ValidationError

from schedrem.config import SchedremConfig, ScheduleConfig


@pytest.mark.parametrize(
    ("config", "expected"),
    [
        ({}, True),
        ({"enabled": True}, True),
        ({"enabled": False}, False),
        ({"disabled": True}, False),
        ({"disabled": False}, True),
    ],
)
def test_global_activation(config, expected):
    assert SchedremConfig(**config).is_enabled is expected


def test_global_activation_flags_are_mutually_exclusive():
    with pytest.raises(ValidationError, match="mutually exclusive"):
        SchedremConfig(enabled=False, disabled=False)


@pytest.mark.parametrize(
    ("config", "expected"),
    [
        ({}, True),
        ({"enabled": True}, True),
        ({"enabled": False}, False),
        ({"disabled": True}, False),
        ({"disabled": False}, True),
    ],
)
def test_schedule_activation(config, expected):
    schedule = ScheduleConfig(message="test", **config)
    assert schedule.is_enabled is expected


def test_schedule_activation_flags_are_mutually_exclusive():
    with pytest.raises(ValidationError, match="mutually exclusive"):
        ScheduleConfig(message="test", enabled=True, disabled=True)


def test_schedule_activation_flags_are_mutually_exclusive_in_global_config():
    with pytest.raises(ValidationError, match="mutually exclusive"):
        SchedremConfig(
            schedules=[{"message": "test", "enabled": False, "disabled": False}],
        )


def test_wait_invalid_date_is_rejected():
    with pytest.raises(ValidationError, match="is invalid"):
        ScheduleConfig(message="test", wait={"year": 2025, "month": 2, "day": 31})


def test_wait_leap_day_is_accepted():
    sch = ScheduleConfig(message="test", wait={"year": 2024, "month": 2, "day": 29})
    assert (sch.wait.year, sch.wait.month, sch.wait.day) == (2024, 2, 29)


@pytest.mark.parametrize("delay", [float("inf"), float("nan"), 1e30])
def test_delay_out_of_timedelta_range_is_rejected(delay):
    with pytest.raises(ValidationError, match="delay"):
        ScheduleConfig(message="test", delay=delay)
