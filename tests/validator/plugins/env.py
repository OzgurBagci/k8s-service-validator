import unittest

from pathlib import Path

from validator.plugins.env import EnvPlugin

class TestEnvPlugin(unittest.TestCase):
    def setUp(self) -> None:
        self.env_plugin = EnvPlugin()

    def tearDown(self) -> None:
        pass

    def test_env_validation_rules(self) -> None:
        """Verifies the validation logic for env."""

        valid_env = {"DB_URL": "pass", "REDIS_URL": "pass", "ENVIRONMENT": "pass"}
        invalid_env_key = {"db_url": "fail", "env": "fail"} # lowercase key
        invalid_env_type = {None: "fail", 1: "fail"} # not string
        
        self.assertEqual(self.env_plugin.validate({"env": valid_env}, Path("d.yml")), [])
        self.assertEqual(self.env_plugin.validate({}, Path("d.yml")), []) # Optional
        self.assertNotEqual(self.env_plugin.validate({"env": invalid_env_key}, Path("d.yml")), [])
        self.assertNotEqual(self.env_plugin.validate({"env": invalid_env_type}, Path("d.yml")), [])
