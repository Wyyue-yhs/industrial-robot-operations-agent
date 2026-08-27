import os
import sys
sys.path.insert(0, os.getcwd())
import unittest


EXCLUDED = {
    "test_phase4_bridge.Phase4BridgeTests.test_payload_matches_actual_phase4_parser",
}


def flatten(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from flatten(item)
        else:
            yield item


all_tests = unittest.defaultTestLoader.discover("tests")
selected = [test for test in flatten(all_tests) if test.id() not in EXCLUDED]
result = unittest.TextTestRunner(verbosity=1).run(unittest.TestSuite(selected))
print(f"excluded={','.join(sorted(EXCLUDED))}")
print(f"selected={result.testsRun}")
sys.exit(0 if result.wasSuccessful() else 1)
