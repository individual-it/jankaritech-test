import json
import unittest
from json_to_table import parse_json_to_table


class TestParseJsonToTable(unittest.TestCase):
    def test_single_object(self):
        data = {
            "id": "12700100000",
            "first_name": "artur",
            "last_name": "test",
            "type": "json",
        }
        result = parse_json_to_table(data)
        self.assertIn("| id          | first_name | last_name | type |", result)
        self.assertIn("| 12700100000 | artur      | test      | json |", result)

    def test_list_of_objects(self):
        data = [
            {"id": "1", "first_name": "artur", "last_name": "test"},
            {"id": "2", "first_name": "jane", "last_name": "doe"},
        ]
        result = parse_json_to_table(data)
        lines = result.splitlines()
        self.assertIn("| id | first_name | last_name |", lines[1])
        self.assertIn("| 1  | artur      | test      |", lines[3])
        self.assertIn("| 2  | jane       | doe       |", lines[4])

    def test_scalar(self):
        result = parse_json_to_table("hello")
        self.assertIn("| value |", result)
        self.assertIn("| hello |", result)

    def test_empty_list(self):
        result = parse_json_to_table([])
        self.assertEqual(result, "No data.")

    def test_nested_values(self):
        data = {"name": "test", "items": ["a", "b"]}
        result = parse_json_to_table(data)
        self.assertIn('| name | items      |', result)
        self.assertIn('| test | ["a", "b"] |', result)


if __name__ == "__main__":
    unittest.main()
