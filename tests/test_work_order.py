import copy
import unittest

from industrial_task_service.work_order import process_work_orders


class ExampleTest(unittest.TestCase):


    def test_SAMPLE(self):
        SAMPLE = [
            {"work_order_id": " WO-001 ", "station_id": " ws-01 ", "priority": 2, "status": "open"},
            {"work_order_id": "WO-002", "station_id": " ", "priority": 1, "status": "OPEN"},
            {"work_order_id": "WO-003", "station_id": "ws-02", "priority": 3, "status": "DONE"},
            {"work_order_id": "WO-004", "station_id": "ws-01", "priority": 1, "status": "OPEN"},
            {"work_order_id": "WO-004", "station_id": "ws-03", "priority": 2, "status": "OPEN"},
        ]

        oldSample = copy.deepcopy(SAMPLE)
        result = process_work_orders(SAMPLE)
        self.assertEqual(result['accepted'], [
            {"work_order_id": "WO-004", "station_id": "WS-01", "priority": 1},
            {"work_order_id": "WO-001", "station_id": "WS-01", "priority": 2},
        ])
        self.assertEqual(
        [item["code"]  for item in result['rejected']],
            ["blank_station", "status_not_open", "duplicate_id"]
            )
        self.assertEqual(oldSample, SAMPLE)

    def test_missing_field_and_bool_priority_are_rejected(self)->None:
        records = [
            {
                "station_id": "WS-01",
                "priority": 1,
                "status": "OPEN",
            },
            {
                "work_order_id": "WO-2",
                "station_id": "WS-01",
                "priority": True,
                "status": "OPEN",
            },
        ]

        result = process_work_orders(records)

        actual_codes = [
            item["code"]
            for item in result["rejected"]
        ]

        self.assertEqual(
            actual_codes,
            ["missing_field", "invalid_priority"],
        )

if __name__ == '__main__':
    unittest.main()