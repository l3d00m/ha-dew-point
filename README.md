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

Home Assistant 2026.11 or newer:

[![Open in the Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=l3d00m&repository=ha-dew-point&category=integration)

Older versions with HACS:

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=l3d00m&repository=ha-dew-point&category=integration)

Click **Download**, then restart Home Assistant.

<details>
<summary>Manual installation</summary>

Copy `custom_components/dew_point` into your `config/custom_components` folder and restart Home Assistant.

</details>

## Setup

[![Add a dew point sensor](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=dew_point)

Or go to **Settings > Devices & services > Helpers > Create helper > Dew point**.

Pick a device that has a temperature and a humidity sensor. If it has more than one of either, you are asked which ones to use. Each device can have one dew point sensor.

Click the button again for every further device. The extra attributes can be turned on or off later in the helper's options:

[![Show your helpers](https://my.home-assistant.io/badges/helpers.svg)](https://my.home-assistant.io/redirect/helpers/?search=dew%20point)

## Development

```sh
pip install -r requirements_test.txt
pytest
```
