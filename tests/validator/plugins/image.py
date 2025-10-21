import unittest

from pathlib import Path

from validator.plugins.image import ImagePlugin

class TestImagePlugin(unittest.TestCase):
    def setUp(self) -> None:
        self.image_plugin = ImagePlugin()

    def tearDown(self) -> None:
        pass

    def test_image_validation_rules(self) -> None:
        """Verifies the validation logic for image."""

        valid_img = "my.registry.com/user-api:1.4.2"
        invalid_img_1 = "my.registry.com/user-api" # Missing version
        invalid_img_2 = "user-api:1.4.2"          # Missing registry
        invalid_img_3 = "my.registry.com:user-api:1.4.2" # Invalid format
        
        self.assertEqual(self.image_plugin.validate({"image": valid_img}, Path("d.yml")), [])
        self.assertNotEqual(self.image_plugin.validate({"image": invalid_img_1}, Path("d.yml")), [])
        self.assertNotEqual(self.image_plugin.validate({"image": invalid_img_2}, Path("d.yml")), [])
        self.assertNotEqual(self.image_plugin.validate({"image": invalid_img_3}, Path("d.yml")), [])
