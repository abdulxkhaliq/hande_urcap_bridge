import importlib.util
import pathlib
import sys
import unittest
from unittest.mock import Mock


SOURCE = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "hande_urcap_bridge.py"


class HandeUrCapBridgeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("hande_urcap_bridge", SOURCE)
        cls.module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = cls.module
        spec.loader.exec_module(cls.module)

    def test_position_conversion_open_and_closed(self):
        bridge = object.__new__(self.module.HandeBridge)
        bridge.pos_open = 0
        bridge.pos_closed = 255

        self.assertAlmostEqual(bridge._to_opening(0), 0.025)
        self.assertAlmostEqual(bridge._to_opening(255), 0.0)
        self.assertEqual(bridge._to_counts(0.025), 0)
        self.assertEqual(bridge._to_counts(0.0), 255)

    def test_position_conversion_is_clamped(self):
        bridge = object.__new__(self.module.HandeBridge)
        bridge.pos_open = 0
        bridge.pos_closed = 255

        self.assertEqual(bridge._to_counts(-1.0), 255)
        self.assertEqual(bridge._to_counts(1.0), 0)
        self.assertAlmostEqual(bridge._to_opening(-100), 0.025)
        self.assertAlmostEqual(bridge._to_opening(255), 0.0)

    def test_force_conversion_uses_supported_range(self):
        self.assertEqual(self.module.HandeBridge._to_force_counts(20.0), 0)
        self.assertEqual(self.module.HandeBridge._to_force_counts(75.0), 128)
        self.assertEqual(self.module.HandeBridge._to_force_counts(130.0), 255)
        self.assertEqual(self.module.HandeBridge._to_force_counts(0.0), 0)
        self.assertEqual(self.module.HandeBridge._to_force_counts(500.0), 255)

    def test_get_parses_urcap_reply(self):
        grip = self.module.URCapGripper("127.0.0.1", 63352)
        grip.sock = Mock()
        grip.sock.recv.return_value = b"POS 128"

        self.assertEqual(grip.get("POS"), 128)
        grip.sock.sendall.assert_called_once_with(b"GET POS\n")

    def test_get_rejects_wrong_response_name(self):
        grip = self.module.URCapGripper("127.0.0.1", 63352)
        grip.sock = Mock()
        grip.sock.recv.return_value = b"STA 3"

        with self.assertRaisesRegex(RuntimeError, "unexpected reply"):
            grip.get("POS")

    def test_set_requires_ack(self):
        grip = self.module.URCapGripper("127.0.0.1", 63352)
        grip.sock = Mock()
        grip.sock.recv.return_value = b"ack"

        grip.set(POS=128, GTO=1)
        grip.sock.sendall.assert_called_once_with(b"SET POS 128 GTO 1\n")


if __name__ == "__main__":
    unittest.main()
