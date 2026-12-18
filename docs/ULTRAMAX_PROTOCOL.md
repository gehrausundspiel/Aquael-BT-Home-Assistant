# ULTRAMAX BT – GATT protocol notes

The following feeding, device information, and additional service observations were contributed by @phaeton82 in PR #1.

Observed on an **ULTRAMAX 2000** (firmware 1.7.0, hardware 1.2.0, software 2.18.0)
and verified by changing settings in the official Aquael app and re-reading the
characteristics. All integers are little-endian. Flow values use a raw scale where
`4096 = 100 %`. Times are seconds after midnight.

## Device Information (0x180A)

| Characteristic | Example |
|---|---|
| 0x2A23 / 0x2A00 | `ULTRAMAX BT` |
| 0x2A24 Model number | `2000` |
| 0x2A26 Firmware revision | `1.7.0` |
| 0x2A27 Hardware revision | `1.2.0` |
| 0x2A28 Software revision | `2.18.0` |
| 0x2A29 Manufacturer | `AQUAEL Sp. z o.o.` |

## Filtration, flow, waves and day/night settings

The maintainer observed the following settings on a separate physical ULTRAMAX BT during development in October 2026. Its identity was read from the Device Information service on December 18, 2026: model 2000, firmware 1.7.0, hardware 1.2.0 and software 2.18.0. The Aquael app settings and GATT observations confirmed the field mappings below. The characteristic suffix is `-98b5-11ed-a8fc-0242ac120002`.

| Characteristic | Format | Meaning | Example observation |
| --- | --- | --- | --- |
| `19b10001` | uint8 | Filtration enabled | `01` (on) |
| `19b10002` | uint32 | Wave mode | 0 = constant, 1 = pulse, 2 = sine, 3 = mode 4 |
| `19b10003` | uint32 | Day flow | 3691 (about 90%) |
| `19b10004` | uint32 | Day minimum flow | 2048 (50%) |
| `19b10005` | uint32 | Night flow | 2876 (about 70%) |
| `19b10006` | uint32 | Night minimum flow | 2048 (50%) |
| `19b10007` | uint32 | Wave period (seconds) | 58 s |
| `19b20001` | uint8 | Day/night mode enabled | `01` (on) |
| `19b20002` | uint32 | Sunrise (seconds after midnight) | 32400 (09:00) |
| `19b20003` | uint32 | Sunset (seconds after midnight) | 77400 (21:30) |
| `19b20004` | uint32 | Transition duration (seconds) | 1800 (30 min) |

The integration reads the combined settings `19b100ee` (at least 25 bytes) and `19b200ee` (at least 13 bytes). Each block starts with an enable byte and contains the corresponding uint32 values in the order shown above. The integration writes the individual characteristics with GATT write response enabled. Flow is encoded as `round(percent * 4096 / 100)`.

The maintainer confirmed the day/night feature worked on the device after installation. Each of the four wave mode values was verified by selecting the mode in the Aquael app and observing the raw value in Home Assistant. The original development record does not contain a per-command physical HA write/read-back log for the core controls.

### Physical Home Assistant write test (December 18, 2026)

On the maintainer's ULTRAMAX 2000 running firmware 1.7.0, Home Assistant 2026.12.2 with Aquael BT v0.2.4 wrote the day minimum flow number entity while the filter was in constant wave mode. The normal day flow setting remained 80%. Each test value was independently read from the physical device with the integration's read-only GATT diagnostics.

| Characteristic | Before | After HA write | After restoration |
| --- | --- | --- | --- |
| `19b10004` | `00 08 00 00` (50%) | `29 08 00 00` (51%) | `00 08 00 00` (50%) |

All exposed writable filtration, scheduling and feeding settings read the same values before and after the test. Individual writes to the other core controls have no separate recorded physical write/read-back test.

## Fish feeding – service `19b30000-98b5-11ed-a8fc-0242ac120002` (new)

| UUID | Type | Meaning |
|---|---|---|
| `19b30001` | uint8 | Fish feeding enabled (0/1) |
| `19b30002` | 4 × uint8 | One byte per feeding time, `01` = enabled (e.g. `01 01 00 00` = times 1 and 2) |
| `19b30003`–`19b30006` | uint32 | Feeding time 1–4 (seconds after midnight) |
| `19b30007` | uint32 | Water flow during feeding (raw, 4096 = 100 %) |
| `19b300ee` | 25 bytes | Combined read: enabled(1) + 4×time enabled(1) + 4×time(4) + flow(4) |

Verification (app → read-back):

| Change in app | Before | After |
|---|---|---|
| Fish feeding enabled | `19b30001 = 00` | `01` |
| Time 1 on | `19b30002 = 00 00 00 00` | `01 00 00 00` |
| Time 1 = 08:00 | `19b30003 = 43200` | `28800` |
| Feeding flow 40 % | `19b30007 = 2048` | `1638` |
| Time 2 on at 11:00 | `19b30002 = 01 00 00 00`, `19b30004 = 43200` | `01 01 00 00`, `39600` |
| Feeding flow 45 % (written from HA) | `1638` | `1843` (shown as 45 % in the app) |

Writing a single feeding-time byte from Home Assistant must send all four bytes;
writing the value as a uint32 bitmask (`03 00 00 00`) is accepted but only enables time 1.
The app does not expose a feeding duration, so it is presumably fixed in firmware.

## Unknown / not used – service `19b00000-98b5-11ed-a8fc-0242ac120002`

| UUID | Props | Observed | Notes |
|---|---|---|---|
| `19b00001` | read/write | 61293 → 61294 within one read | counts up once per second (timer) |
| `19b00003` | read/write/notify | 160 | live value? |
| `19b00004` | read/write | 174 | |
| `19b00005` | read/write | 0 | |
| `19b000ee` | read | combined | |

Not exposed by the app; left untouched (no writes).

## Other services (not used)

- `d6f1d96d-594c-4c53-b1c6-144a1dfde6d8` with `7ad671aa…` (read/write/notify) and
  `23408888…` (write) – likely firmware update; do not write.
- `4c8765b0-1207-481f-8c37-246097cdd961` / `4c8765b1…` – second seconds counter.

## Advertisement (service data UUID `0xA0B7`)

`41 51 | xx xx | <MAC 6 bytes> | 07 | 00 E0 A1 xx xx 9C 09 00 …`
Byte 10 `0x07` = ULTRAMAX. Bytes 16–17 match the current day flow raw value
(`9C 09` = 2460 ≈ 60 %).

## Integration scope

The feeding extension lives in `custom_components/aquael_bt/feeding.py`.
It uses its own coordinator and one additional Bluetooth read per minute.
Normal filter and heater polling, settings and entity IDs are unchanged.
Only feeding service UUIDs are read or written by this extension.
Each feeding write reads fresh device data and serializes the complete
read-modify-write transaction, including the cache update.
