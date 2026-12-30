"""Issue #6 through Home Assistant discovery, setup and entity commands."""

import asyncio
import unittest
from datetime import time
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import UpdateFailed

from custom_components.aquael_bt import (
    async_setup_entry,
    config_flow,
    feeding,
    gatt,
    number,
    parser,
    select,
    sensor,
    switch,
)
from custom_components.aquael_bt import time as times
from custom_components.aquael_bt.const import SERVICE_DATA_UUID

ADDRESS = "AA:BB:CC:DD:EE:FF"
SUFFIX = "-341f-435e-a93c-ebf6b117074c"
MODEL = "HyperMax 4500 BT"


class HyperMaxTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.hass = HomeAssistant("/tmp/aquael-hypermax-test")
        self.info = SimpleNamespace(
            address=ADDRESS,
            name="Hyper Max BT",
            rssi=-50,
            service_data={
                SERVICE_DATA_UUID: bytes.fromhex(
                    "415140cce465b89b568e0300e0a01c2d46000000"
                )
            },
        )
        self.entry = SimpleNamespace(
            unique_id=ADDRESS, entry_id="test", async_on_unload=MagicMock()
        )
        self.enterContext(
            patch.object(parser, "async_last_service_info", return_value=self.info)
        )
        self.scanners = self.enterContext(
            patch.object(parser, "async_scanner_devices_by_address", return_value=[])
        )
        self.enterContext(patch("homeassistant.helpers.frame.report_usage"))
        self.blocks = {
            "b2a100ee" + SUFFIX: bytes(25) + bytes.fromhex("78563412"),
            "b2a200ee" + SUFFIX: bytes(13),
            "b2a300ee" + SUFFIX: bytearray(25),
        }
        self.client = AsyncMock()
        self.client.read_gatt_char.side_effect = self.blocks.__getitem__
        self.enterContext(
            patch.object(
                gatt.AquaelGattCoordinator, "_async_connect", return_value=self.client
            )
        )

    async def test_bluetooth_discovery(self):
        flow = config_flow.AquaelBTConfigFlow()
        flow.context = {}
        flow.async_set_unique_id = AsyncMock()
        flow._abort_if_unique_id_configured = MagicMock()
        result = await flow.async_step_bluetooth(self.info)
        self.assertEqual(result["title"], MODEL)
        flow.async_set_unique_id.assert_awaited_once_with(ADDRESS)
        self.info.service_data[SERVICE_DATA_UUID] = b"AQ"
        self.assertEqual(
            (await flow.async_step_bluetooth(self.info))["reason"], "not_supported"
        )
        self.assertIsNone(parser.async_find_advertisement(self.hass, ADDRESS))
        self.info.service_data.clear()
        self.scanners.return_value = [
            SimpleNamespace(
                advertisement=SimpleNamespace(
                    service_data={SERVICE_DATA_UUID: b""}, rssi=-60
                )
            )
        ]
        self.assertIsNone(parser.async_find_advertisement(self.hass, ADDRESS))

    async def test_restart_name_only_and_entities(self):
        self.info.service_data.clear()
        self.hass.config_entries = MagicMock()
        with (
            patch.object(
                self.hass.config_entries, "async_forward_entry_setups", new=AsyncMock()
            ),
            patch("custom_components.aquael_bt.PassiveBluetoothProcessorCoordinator"),
        ):
            self.assertTrue(await async_setup_entry(self.hass, self.entry))
        entities = {}
        for module in (sensor, switch, number, select, times):
            await module.async_setup_entry(
                self.hass,
                self.entry,
                lambda items: entities.update(
                    {item.unique_id.removeprefix(ADDRESS + "_"): item for item in items}
                ),
            )
        self.assertEqual(len(entities), 23)
        for entity in entities.values():
            self.assertEqual(entity.device_info["model"], MODEL)
        self.assertEqual(entities["current_flow_raw"].native_value, 0x12345678)
        self.assertIsNone(entities["current_flow_raw"].native_unit_of_measurement)
        # Observe optimistic cache updates before the next device poll.
        entities["filtration"].coordinator.async_request_refresh = AsyncMock()
        await entities["filtration"].async_turn_on()
        await entities["wave_mode"].async_select_option("Pulswelle")
        await entities["flow"].async_set_native_value(75)
        await entities["day_night_mode"].async_turn_on()
        await entities["sunrise"].async_set_value(time(8))
        self.assertTrue(entities["filtration"].is_on)
        self.assertEqual(entities["wave_mode_raw"].native_value, 1)
        self.assertEqual(entities["flow"].native_value, 75)
        self.assertEqual(entities["sunrise"].native_value, time(8))
        self.assertEqual(
            [c.args[0] for c in self.client.write_gatt_char.await_args_list],
            [
                "b2a" + code + SUFFIX
                for code in ("10001", "10002", "10003", "20001", "20002")
            ],
        )

    async def test_parallel_feeding(self):
        coordinator = await feeding.async_get_feeding_coordinator(
            self.hass, self.entry, 3
        )
        block = self.blocks["b2a300ee" + SUFFIX]
        block[4] = 1

        async def write(uuid, payload, *, response):
            await asyncio.sleep(0)
            if uuid == "b2a30002" + SUFFIX:
                block[1:5] = payload

        self.client.write_gatt_char.side_effect = write
        await asyncio.gather(
            *(coordinator.async_set_slot_enabled(i, True) for i in (1, 2))
        )
        self.assertEqual(block[1:5], bytes([1, 1, 0, 1]))
        await coordinator.async_set_time(4, time(12))
        self.assertEqual(
            self.client.write_gatt_char.await_args.args[0], "b2a30006" + SUFFIX
        )

    async def test_missing_services_and_truncated_blocks(self):
        del self.blocks["b2a300ee" + SUFFIX]
        optional = feeding.AquaelFeedingCoordinator(self.hass, ADDRESS, 3)
        with self.assertRaises(UpdateFailed):
            await optional._async_update_data()
        base = gatt.AquaelGattCoordinator(self.hass, ADDRESS, 3)
        self.assertIn("filtration", await base._async_update_data())
        for key in list(self.blocks):
            original = self.blocks.pop(key)
            with self.assertRaises(UpdateFailed):
                await base._async_update_data()
            self.blocks[key] = original[:-1]
            with self.assertRaises(UpdateFailed):
                await base._async_update_data()
            self.blocks[key] = original

    async def test_existing_switch_id_and_wire_uuid(self):
        for kind, key, uuid in (
            (7, "filtration", "19b10001-98b5-11ed-a8fc-0242ac120002"),
            (4, "heating", "b3a10001-8df0-11ee-b9d1-0242ac120002"),
        ):
            base = gatt.AquaelGattCoordinator(self.hass, ADDRESS, kind)
            base.async_request_refresh = AsyncMock()
            items = []
            with (
                patch.object(switch, "async_get_gatt_coordinator", return_value=base),
                patch.object(switch, "async_get_feeding_switches", return_value=[]),
            ):
                await switch.async_setup_entry(self.hass, self.entry, items.extend)
            self.assertEqual(items[0].unique_id, ADDRESS + "_" + key)
            await items[0].async_turn_on()
            self.client.write_gatt_char.assert_awaited_with(
                uuid, bytes([1]), response=True
            )
