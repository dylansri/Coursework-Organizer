# Run with: python -m unittest test_organizer.py

import os
import tempfile
import unittest
from datetime import date

from coursework_organizer import (check_date, get_color, sort_work,
                                  filter_work, save_work, load_work)

TODAY = date(2026, 12, 1)


def make(title, course, due, priority="Medium", status="Not Started"):
    return {"title": title, "course": course, "due": due,
            "priority": priority, "status": status, "notes": ""}


class TestOrganizer(unittest.TestCase):
    def setUp(self):
        self.work = [
            make("Essay", "English", "2026-12-10", "Low"),
            make("Lab report", "Science", "2026-11-28", "High"),
            make("Quiz", "Math", "2026-12-02", "Medium", "Done"),
            make("Reading", "English", ""),
        ]

    def test_check_date(self):
        self.assertTrue(check_date("2026-12-25"))
        self.assertTrue(check_date(""))
        self.assertFalse(check_date("next friday"))

    def test_colors(self):
        self.assertEqual(get_color(self.work[0], TODAY), "")
        self.assertEqual(get_color(self.work[1], TODAY), "overdue")
        self.assertEqual(get_color(self.work[2], TODAY), "done")
        self.assertEqual(get_color(make("x", "", "2026-12-03"), TODAY), "soon")

    def test_sort(self):
        titles = [w["title"] for w in sort_work(self.work, "Due Date")]
        self.assertEqual(titles, ["Lab report", "Quiz", "Essay", "Reading"])
        self.assertEqual(sort_work(self.work, "Priority")[0]["title"], "Lab report")

    def test_filter(self):
        self.assertEqual(len(filter_work(self.work, "Not Done", "", TODAY)), 3)
        self.assertEqual(len(filter_work(self.work, "Done", "", TODAY)), 1)
        self.assertEqual(len(filter_work(self.work, "Overdue", "", TODAY)), 1)
        self.assertEqual(len(filter_work(self.work, "All", "english", TODAY)), 2)

    def test_save_and_load(self):
        path = os.path.join(tempfile.mkdtemp(), "test.json")
        self.assertEqual(load_work(path), [])
        save_work(path, self.work)
        self.assertEqual(load_work(path), self.work)


if __name__ == "__main__":
    unittest.main()
