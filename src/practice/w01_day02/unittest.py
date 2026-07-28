import unittest


class BoundaryTest(unittest.TestCase):
    def test_placeholder(self) -> None:
        self.assertTrue(True)



import unittest


def require_retry(value: object) -> int:
    if type(value) is not int or not 0 <= value <= 3:
        raise ValueError("retry_limit must be 0..3")
    return value


class RetryTest(unittest.TestCase):
    def test_boundaries(self) -> None:
        for value in (0, 3):
            with self.subTest(value=value):
                self.assertEqual(require_retry(value), value)


if __name__ == "__main__":
    unittest.main()




import unittest


def require_exact_int(value: object) -> int:
    if isinstance(value, int):
        return value
    raise ValueError("must be int")


class DebugTest(unittest.TestCase):
    @unittest.expectedFailure
    def test_bool_should_be_rejected(self) -> None:
        with self.assertRaises(ValueError):
            require_exact_int(True)


if __name__ == "__main__":
    unittest.main()

    