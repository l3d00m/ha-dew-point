# Dew point for Home Assistant

> [!WARNING]
> **AI slop notice:** This integration was written largely by an AI model. The code has been reviewed and is covered by tests, but use it at your own risk.

Adds a dew point sensor to any device that has both a temperature sensor and a humidity sensor. The new sensor appears on the same device and updates whenever one of the source sensors changes.

Optional extra attributes:

| Attribute | Unit | Meaning |
| --- | --- | --- |
| `dew_point_depression` | °C | Air temperature minus dew point |
| `absolute_humidity` | g/m³ | Water vapor per cubic meter of air |
| `frost_point` | °C | Frost point, only when the air temperature is at or below 0 °C |

The calculation uses the Magnus formula (valid from -45 °C to 60 °C). All extra attribute values are in °C.

## Installation

1. In Home Assistant, open the Marketplace (HACS on versions older than 2026.11) and add `https://github.com/l3d00m/ha-dew-point` as a custom repository of type **Integration**.
2. Install **Dew point** and restart Home Assistant.

Manual installation: copy `custom_components/dew_point` into your `config/custom_components` folder and restart.

## Setup

Go to **Settings > Devices & services > Helpers > Create helper > Dew point** and pick a device. If the device has more than one temperature or humidity sensor, you are asked which ones to use. Each device can have one dew point sensor.

The extra attributes can be turned on or off later in the helper's options.

## Development

```sh
pip install -r requirements_test.txt
pytest
```
