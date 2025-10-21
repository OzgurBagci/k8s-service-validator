import unittest

from typing import (List)

# Import plugin tests here
from .env import TestEnvPlugin
from .image import TestImagePlugin
from .replicas import TestReplicasPlugin

ENABLED_TESTS: List[unittest.TestSuite] = [TestEnvPlugin, TestImagePlugin, TestReplicasPlugin] # Add plugin tests here to enable them

def get_plugin_tests() -> List[unittest.TestSuite]:
    return ENABLED_TESTS
