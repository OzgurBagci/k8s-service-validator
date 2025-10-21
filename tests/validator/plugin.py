import unittest

from pathlib import Path
from typing import (Dict, Any, List)

from validator.validator import ConfigValidator

class TestConfigValidator(unittest.TestCase):
    def setUp(self) -> None:
        pass
    
    def tearDown(self) -> None:
        pass

    def test_plugin_functionality(self) -> None:
        """Verifies that the plugin registration system works."""

        # Define a custom plugin for this test
        class CustomRulePlugin:
            def validate(self, config: Dict[str, Any], file_path: Path) -> List[str]:
                if "metadata" not in config:
                    return ["Missing required 'metadata' key"]
                if not config.get("metadata", {}).get("owner"):
                    return ["'metadata.owner' key is missing"]
                return []
 
        config_fail_1 = {"service": "test"} # Missing metadata
        config_fail_2 = {"metadata": {"team": "alpha"}} # Missing owner
        config_pass = {"metadata": {"owner": "test-team"}}

        # Test the plugin directly
        plugin = CustomRulePlugin()
        self.assertIn(
            "Missing required 'metadata' key",
            plugin.validate(config_fail_1, Path("d.yml"))
        )
        self.assertIn(
            "'metadata.owner' key is missing",
            plugin.validate(config_fail_2, Path("d.yml"))
        )
        self.assertEqual(
            plugin.validate(config_pass, Path("d.yml")),
            []
        )

        # This validator will now use *only* the CustomRulePlugin
        validator = ConfigValidator(Path("."), max_workers=1)
        validator.plugins = [CustomRulePlugin()]
