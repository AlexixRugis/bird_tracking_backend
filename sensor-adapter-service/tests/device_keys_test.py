import unittest
from unittest.mock import patch

from app.adapters.signature import sign_packet, verify_packet
from app.core.device_keys import (
    KEY_BYTES,
    RANDOM_ID_ATTEMPTS,
    DeviceAlreadyProvisionedError,
    get_device_key,
    provision_device,
)
from tests.sqlite_db import create_device_keys_table, use_sqlite_device_keys

RANDOM_ID = "app.core.device_keys.secrets.token_hex"


class TestDeviceKeys(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        await create_device_keys_table(use_sqlite_device_keys(self))

    async def test_key_is_found_by_device_id_from_packet(self):
        device_id, key = await provision_device("0A0B0C0D")

        # Парсер пакетов получает device_id через bytes.hex()
        packet_device_id = bytes([0x0A, 0x0B, 0x0C, 0x0D]).hex()
        self.assertEqual(device_id, packet_device_id)
        self.assertEqual(await get_device_key(packet_device_id), key)
        self.assertEqual(len(key), KEY_BYTES)

    async def test_packet_from_unknown_device_is_rejected_without_error(self):
        # Неизвестному трекеру сервер не отвечает вовсе, исключение превратилось бы в ответ ERR
        await provision_device("0a0b0c0d")
        packet = sign_packet(bytes(KEY_BYTES), bytes.fromhex("0a0b0c0e"))

        key = await get_device_key("0a0b0c0e")

        self.assertIsNone(key)
        self.assertFalse(verify_packet(key, packet))

    async def test_provisioned_device_keeps_its_key(self):
        # Новый ключ отрезал бы трекер, который уже работает со старым
        _, key = await provision_device("0a0b0c0d")

        with self.assertRaises(DeviceAlreadyProvisionedError):
            await provision_device("0A0B0C0D")
        self.assertEqual(await get_device_key("0a0b0c0d"), key)

    async def test_invalid_device_id_is_rejected(self):
        for device_id in ["", "0a0b0c", "0a0b0c0d0e", "0a0b0c0g"]:
            with self.subTest(device_id=device_id), self.assertRaises(ValueError):
                await provision_device(device_id)

    async def test_reserved_device_id_is_rejected(self):
        for device_id in ["00000000", "FFFFFFFF"]:
            with self.subTest(device_id=device_id), self.assertRaises(ValueError):
                await provision_device(device_id)
            self.assertIsNone(await get_device_key(device_id.lower()))

    async def test_random_device_id_skips_taken_and_reserved(self):
        _, taken_key = await provision_device("0a0b0c0d")

        candidates = ["0a0b0c0d", "ffffffff", "00000000", "1a2b3c4d"]
        with patch(RANDOM_ID, side_effect=candidates):
            device_id, key = await provision_device()

        self.assertEqual(device_id, "1a2b3c4d")
        self.assertEqual(await get_device_key("1a2b3c4d"), key)
        self.assertEqual(await get_device_key("0a0b0c0d"), taken_key)

    async def test_random_device_id_gives_up_instead_of_looping(self):
        await provision_device("0a0b0c0d")

        with (
            patch(RANDOM_ID, return_value="0a0b0c0d") as random_id,
            self.assertRaises(RuntimeError),
        ):
            await provision_device()

        self.assertEqual(random_id.call_count, RANDOM_ID_ATTEMPTS)
