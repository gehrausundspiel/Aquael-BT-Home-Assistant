# Flow Heater BT – GATT protocol and verification notes

## Physical device observations

The maintainer used a physical Flow Heater BT during development in October 2026 and for the write/read-back test on December 18, 2026. Its Device Information service (`0x180A`) returned the following identity values on the latter date.

| Characteristic | Value |
| --- | --- |
| `0x2A24` Model number | `Flow Heater BT` |
| `0x2A26` Firmware | `1.3.0` |
| `0x2A27` Hardware | `v10` |
| `0x2A28` Software | `2.4.0` |
| `0x2A29` Manufacturer | `AQUAEL Sp. z o.o.` |

The settings below were observed in a GATT diagnostic read and matched to the values displayed in the Aquael app. The 150 W value is the configured power limit. All multi-byte values are unsigned little-endian integers.

| Characteristic | Format | Meaning | Observed value |
| --- | --- | --- | --- |
| `b3a10001` | uint8 | Heating enabled | `01` (on) |
| `b3a10002` | uint32 | Day setpoint (hundredths of °C) | 2500 (25.0 °C) |
| `b3a10003` | uint32 | Night setpoint (hundredths of °C) | 1900 (19.0 °C) |
| `b3a10004` | uint32 | Heating power limit (W) | 150 W |
| `b3a20001` | uint8 | Day and night mode enabled | `01` (on) |
| `b3a20002` | uint32 | Sunrise (seconds after midnight) | 43200 (12:00) |
| `b3a20003` | uint32 | Sunset (seconds after midnight) | 72000 (20:00) |
| `b3a20004` | uint32 | Mode transition duration (seconds) | 3600 (60 min) |

These characteristics use the suffix `-8df0-11ee-b9d1-0242ac120002`.

## Settings reads and writes

The integration reads the two combined characteristic values `b3a100ee` and `b3a200ee`, each at least 13 bytes long. Each block starts with a one-byte enable flag followed by three uint32 values in the order shown above. The extra bytes in the heating block are outside the settings parsed by the integration. The corresponding switches, numbers and time entities write the individual characteristics with GATT write response enabled. Boolean writes send `00` or `01` and uint32 writes send four bytes.

## Physical Home Assistant write test (December 18, 2026)

Home Assistant 2026.12.2 with Aquael BT v0.2.4, connected through Bluetooth. The fixed-temperature mode was enabled and the day setpoint remained at 24.0 °C. The inactive night setpoint was changed via its Home Assistant number entity. Each value was independently read from the device using the integration's read-only GATT diagnostics.

| Characteristic | Before | After HA write | After restoration |
| --- | --- | --- | --- |
| `b3a10003` | `60 09 00 00` (24.0 °C) | `6A 09 00 00` (24.1 °C) | `60 09 00 00` (24.0 °C) |

All exposed writable settings read the same values before and after the test. The maintainer had previously confirmed the control interface operated on the physical heater. The original development record also confirms that both switches reported their enabled state and that the time and number entities were available. Individual writes to the remaining controls have no separate recorded physical write/read-back test.
