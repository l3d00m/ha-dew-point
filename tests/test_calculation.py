import pytest

from custom_components.dew_point.calculation import (
    absolute_humidity,
    dew_point,
    frost_point,
)


@pytest.mark.parametrize(
    ("temperature", "humidity", "expected"),
    [(20.0, 50.0, 9.26), (25.0, 80.0, 21.31), (0.0, 100.0, 0.0), (-10.0, 70.0, -14.44)],
)
def test_dew_point(temperature, humidity, expected):
    assert dew_point(temperature, humidity) == pytest.approx(expected, abs=0.05)


def test_out_of_range():
    assert dew_point(20.0, 0.0) is None
    assert dew_point(70.0, 50.0) is None
    assert dew_point(-50.0, 50.0) is None


def test_humidity_above_100_is_clamped():
    assert dew_point(20.0, 105.0) == pytest.approx(20.0)


def test_frost_point():
    assert frost_point(5.0, 50.0) is None
    assert frost_point(-10.0, 70.0) == pytest.approx(-12.87, abs=0.05)


def test_absolute_humidity():
    assert absolute_humidity(20.0, 50.0) == pytest.approx(8.63, abs=0.05)
