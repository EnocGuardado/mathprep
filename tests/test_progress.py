"""Saved progress: what a finished problem stores, and what the page reads back."""

import os
import sqlite3
import tempfile
import unittest
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

from mathprep import progress


class ProgressTest(unittest.TestCase):
    def setUp(self) -> None:
        self._database = tempfile.TemporaryDirectory()
        self.path = Path(self._database.name) / "progress.db"
        os.environ["MATHPREP_DB"] = str(self.path)

    def tearDown(self) -> None:
        del os.environ["MATHPREP_DB"]
        self._database.cleanup()

    def test_counts_finished_and_unaided_per_level(self) -> None:
        progress.save("linear-equations", 1, True)
        progress.save("linear-equations", 2, True)
        progress.save("linear-equations", 2, False)
        progress.save("linear-equations", 2, False)

        self.assertEqual(
            {1: progress.Score(1, 1), 2: progress.Score(3, 1)},
            progress.score("linear-equations"),
        )

    def test_units_are_counted_separately(self) -> None:
        progress.save("linear-equations", 1, True)
        progress.save("algebra-2", 1, False)

        self.assertEqual({1: progress.Score(1, 1)}, progress.score("linear-equations"))
        self.assertEqual({1: progress.Score(1, 0)}, progress.score("algebra-2"))

    def test_no_problems_yet_gives_no_counts(self) -> None:
        self.assertEqual({}, progress.score("linear-equations"))

    def test_each_record_keeps_the_time_the_problem_was_finished(self) -> None:
        progress.save("linear-equations", 1, True)

        self.assertTrue(self.path.exists())
        with closing(sqlite3.connect(self.path)) as connection:
            time, unit, level, unaided = connection.execute("SELECT * FROM progress").fetchone()

        self.assertEqual("linear-equations", unit)
        self.assertEqual(1, level)
        self.assertEqual(1, unaided)
        self.assertEqual(timezone.utc, datetime.fromisoformat(time).tzinfo)

    def test_the_database_is_read_from_the_environment_variable(self) -> None:
        progress.save("linear-equations", 1, True)

        with closing(sqlite3.connect(self.path)) as connection:
            count = connection.execute("SELECT COUNT(*) FROM progress").fetchone()[0]

        self.assertEqual(1, count)

    def test_without_the_variable_the_database_sits_in_the_current_folder(self) -> None:
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertEqual("mathprep.db", progress.database_path())


if __name__ == "__main__":
    unittest.main()
