import unittest
import sys

from .validator.plugins import get_plugin_tests
from .validator.plugin import TestConfigValidator

def run_unit_tests():
    suite = unittest.TestSuite()

    suite.addTest(unittest.makeSuite(TestConfigValidator))

    plugin_tests = get_plugin_tests()
    for test in plugin_tests:
        suite.addTest(unittest.makeSuite(test))
    
    runner = unittest.TextTestRunner()
    result = runner.run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)
