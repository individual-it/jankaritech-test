import json
import unittest
from json_to_table import parse_json_to_table


class TestParseJsonToTable(unittest.TestCase):
    def test_headings_only_once(self):
        data = [
            {"name": "JSON converter", "language": "LISP"},
            {"name": "CSV converter", "language": "Python"},
        ]
        result = parse_json_to_table(data)
        self.assertEqual(result.count("name"), 1)
        self.assertEqual(result.count("language"), 1)

    def test_cells_under_headings(self):
        data = [
            {"name": "JSON converter", "language": "LISP"},
            {"name": "CSV converter", "language": "Python"},
        ]
        result = parse_json_to_table(data)
        self.assertIn("| JSON converter | LISP     |", result)
        self.assertIn("| CSV converter  | Python   |", result)

    def test_column_width_from_longest_string(self):
        data = [
            {"name": "JSON converter", "language": "LISP"},
            {"name": "CSV converter", "language": "Python"},
        ]
        result = parse_json_to_table(data)
        # "JSON converter" is the longest name -> header row must be wide enough
        header_line = [line for line in result.splitlines() if "name" in line][0]
        self.assertIn("| name           |", header_line)
        # "language" header (8 chars) is wider than any data value
        self.assertIn("| language |", result)
        self.assertIn("| Python   |", result)

    def test_missing_keys_replaced_with_asterisk(self):
        data = [
            {"name": "CSV converter", "language": "Python", "quality": "bad"},
            {"name": "Graph display", "language": "R"},
        ]
        result = parse_json_to_table(data)
        self.assertIn("| Graph display | R        | *       |", result)

    def test_columns_separated_by_pipe(self):
        data = [{"name": "test", "language": "Python"}]
        result = parse_json_to_table(data)
        for line in result.splitlines():
            self.assertTrue(line.startswith(("|", "+")))
            self.assertTrue(line.endswith(("|", "+")))

    def test_cell_content_has_leading_and_trailing_space(self):
        data = [{"name": "test"}]
        result = parse_json_to_table(data)
        header_line = [line for line in result.splitlines() if "name" in line][0]
        self.assertIn("| name |", header_line)
        data_line = [line for line in result.splitlines() if "test" in line][0]
        self.assertIn("| test |", data_line)

    def test_corners_are_plus(self):
        data = [{"name": "test"}]
        result = parse_json_to_table(data)
        for line in result.splitlines():
            if not line:
                continue
            if line[0] != "|":
                self.assertTrue(line.startswith("+"))
                self.assertTrue(line.endswith("+"))

    def test_top_and_bottom_lines_are_dashes(self):
        data = [{"name": "test"}]
        result = parse_json_to_table(data)
        lines = [line for line in result.splitlines() if line]
        self.assertTrue(set(lines[0].strip("+")).issubset({"-", "+"}))
        self.assertTrue(set(lines[-1].strip("+")).issubset({"-", "+"}))

    def test_header_below_line_is_tildes(self):
        data = [{"name": "test"}]
        result = parse_json_to_table(data)
        lines = result.splitlines()
        header_index = next(
            i for i, line in enumerate(lines) if "name" in line
        )
        separator = lines[header_index + 1]
        self.assertTrue(set(separator.strip("+")).issubset({"~", "+"}))

    def test_example_from_issue(self):
        data = [
            {"name": "JSON converter", "language": "LISP", "accessibility": "high priority", "quality": "good", "tests": "don't exist"},
            {"name": "CSV converter", "language": "Python", "quality": "bad", "tests": "exist"},
            {"name": "Graph display", "language": "R", "tests": "should be done"},
            {"name": "IoT monitor", "language": "JS", "accessibility": "not needed", "tests": "none"},
        ]
        expected = """+----------------+----------+---------------+---------+----------------+
| name           | language | accessibility | quality | tests          |
+~~~~~~~~~~~~~~~~+~~~~~~~~~~+~~~~~~~~~~~~~~~+~~~~~~~~~+~~~~~~~~~~~~~~~~+
| JSON converter | LISP     | high priority | good    | don't exist    |
| CSV converter  | Python   | *             | bad     | exist          |
| Graph display  | R        | *             | *       | should be done |
| IoT monitor    | JS       | not needed    | *       | none           |
+----------------+----------+---------------+---------+----------------+"""
        self.assertEqual(parse_json_to_table(data), expected)


if __name__ == "__main__":
    unittest.main()
