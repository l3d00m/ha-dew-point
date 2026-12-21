from math import exp, log

MIN_TEMPERATURE_C = -45.0
MAX_TEMPERATURE_C = 60.0

_WATER = (17.62, 243.12)
_ICE = (22.46, 272.62)


def _valid(temperature_c: float, humidity: float) -> bool:
    return humidity > 0 and MIN_TEMPERATURE_C <= temperature_c <= MAX_TEMPERATURE_C


def _gamma(temperature_c: float, humidity: float) -> float:
    a, b = _WATER
    return log(min(humidity, 100.0) / 100) + a * temperature_c / (b + temperature_c)


def _invert(gamma: float, a: float, b: float) -> float:
    return b * gamma / (a - gamma)


def dew_point(temperature_c: float, humidity: float) -> float | None:
    if not _valid(temperature_c, humidity):
        return None
    return _invert(_gamma(temperature_c, humidity), *_WATER)


def frost_point(temperature_c: float, humidity: float) -> float | None:
    if temperature_c > 0 or not _valid(temperature_c, humidity):
        return None
    return _invert(_gamma(temperature_c, humidity), *_ICE)


def absolute_humidity(temperature_c: float, humidity: float) -> float | None:
    if not _valid(temperature_c, humidity):
        return None
    vapor_pressure = (
        min(humidity, 100.0) / 100 * 6.112 * exp(17.62 * temperature_c / (243.12 + temperature_c))
    )
    return 216.7 * vapor_pressure / (273.15 + temperature_c)
