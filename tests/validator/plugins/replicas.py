import unittest

from pathlib import Path

from validator.plugins.replicas import ReplicasPlugin

class TestReplicasPlugin(unittest.TestCase):
    def setUp(self) -> None:
        self.replicas_plugin = ReplicasPlugin()

    def tearDown(self) -> None:
        pass

    def test_replicas_validation_rules(self) -> None:
        """Verifies the validation logic for replicas."""
 
        self.assertEqual(self.replicas_plugin.validate({"replicas": 1}, Path("d.yml")), [])
        self.assertEqual(self.replicas_plugin.validate({"replicas": 50}, Path("d.yml")), [])
        self.assertNotEqual(self.replicas_plugin.validate({"replicas": 0}, Path("d.yml")), [])
        self.assertNotEqual(self.replicas_plugin.validate({"replicas": 51}, Path("d.yml")), [])
        self.assertNotEqual(self.replicas_plugin.validate({"replicas": "3"}, Path("d.yml")), [])
