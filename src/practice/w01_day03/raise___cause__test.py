




class Missing(Exception):
    pass



def lookup(items: dict[str, str], key: str) -> str:
    try:
        return items[key]
    except KeyError as exc:
        raise Missing(f"missing: {key}") from exc


def get_item(items: dict[str, int], key: str) -> int:
    try:
        return items[key]
    except KeyError as exc:
        raise Missing(key) from exc


try:
    lookup({"T-1": "pending"}, 1)
except Missing as exc:
    print(str(exc),type(exc.__cause__).__name__) #KeyError
    print(str(exc), repr(exc.__cause__)) #公开消息包含业务 ID，cause 保留字典键。

try:
    {}["T-1"]
except KeyError as exc:
    try:
        raise Missing("T-1") from exc
    # except 异常类型 as 变量名:
    except Missing as translated:
        print(type(translated.__cause__).__name__)


try:
    raise KeyError("T-1")
except KeyError as exc:
    raise LookupError("task missing") from exc


class ChainTest(unittest.TestCase):
    def test_public_type_and_private_cause(self) -> None:
        with self.assertRaises(Missing) as caught:
            get_item({}, "R-7")
        self.assertEqual(str(caught.exception), "R-7")
        self.assertIsInstance(caught.exception.__cause__, KeyError)
        self.assertEqual(caught.exception.__cause__.args, ("R-7",))

if __name__ == "__main__":
    unittest.main()

