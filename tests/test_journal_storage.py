import pytest
import sqlite3
from datetime import date, timedelta

import journal_storage


# Prevent tests from modifying the actual Chroma database
class FakeVectorStore:
    def add_documents(self, documents):
        pass


@pytest.fixture
def setup_database(tmp_path, monkeypatch):

    # Use a temporary SQLite database for testing
    test_db = tmp_path / "test_journal.db"

    monkeypatch.setattr(
        journal_storage,
        "DB_PATH",
        str(test_db)
    )

    monkeypatch.setattr(
        journal_storage,
        "vector_store",
        FakeVectorStore()
    )

    journal_storage.initialize_storage()

    return test_db


def sample_analysis(score=7):

    return {
        "summary": "Had a productive day.",
        "mood_score": score,
        "mood": "Happy",
        "emotions": ["Joy", "Confidence"],
        "key_themes": ["Work", "Growth"],
        "sentiment": "positive"
    }


# T11: Save a journal entry
def test_save_entry(setup_database):

    entry_id = journal_storage.save_entry(
        "Today was a good day.",
        sample_analysis()
    )

    assert entry_id is not None

    with sqlite3.connect(setup_database) as conn:
        result = conn.execute(
            "SELECT text FROM journal_entries WHERE id=?",
            (entry_id,)
        ).fetchone()

    assert result[0] == "Today was a good day."


# T12: Save mood score
def test_save_mood_score(setup_database):

    entry_id = journal_storage.save_entry(
        "I feel happy.",
        sample_analysis(8)
    )

    with sqlite3.connect(setup_database) as conn:
        result = conn.execute(
            "SELECT mood_score FROM journal_entries WHERE id=?",
            (entry_id,)
        ).fetchone()

    assert result[0] == 8


# T13: Save emotions and summary
def test_save_emotions_and_summary(setup_database):

    entry_id = journal_storage.save_entry(
        "A wonderful day.",
        sample_analysis()
    )

    with sqlite3.connect(setup_database) as conn:
        result = conn.execute(
            "SELECT emotions, summary FROM journal_entries WHERE id=?",
            (entry_id,)
        ).fetchone()

    assert "Joy" in result[0]
    assert "Confidence" in result[0]
    assert result[1] == "Had a productive day."


# T14: Save multiple entries
def test_save_multiple_entries(setup_database):

    id1 = journal_storage.save_entry(
        "Entry one", sample_analysis(6)
    )

    id2 = journal_storage.save_entry(
        "Entry two", sample_analysis(8)
    )

    assert id1 != id2

    with sqlite3.connect(setup_database) as conn:
        count = conn.execute(
            "SELECT COUNT(*) FROM journal_entries"
        ).fetchone()[0]

    assert count == 2


# T15: Retrieve entries by date
def test_retrieve_entries_by_date(setup_database):

    today = date.today().isoformat()

    journal_storage.save_entry(
        "Today's entry",
        sample_analysis()
    )

    entries = journal_storage.get_entries_by_date(
        today, today
    )

    assert len(entries) == 1
    assert entries[0]["text"] == "Today's entry"


# T16: Retrieve entries for an empty date range
def test_empty_date_range(setup_database):

    yesterday = (
        date.today() - timedelta(days=10)
    ).isoformat()

    entries = journal_storage.get_entries_by_date(
        yesterday, yesterday
    )

    assert entries == []


# T17: Calculate mood average
def test_mood_average(setup_database):

    today = date.today().isoformat()

    journal_storage.save_entry(
        "Entry one", sample_analysis(4)
    )

    journal_storage.save_entry(
        "Entry two", sample_analysis(8)
    )

    average = journal_storage.get_mood_average(
        today, today
    )

    assert average == 6.0


# T18: Calculate average with one entry
def test_single_entry_average(setup_database):

    today = date.today().isoformat()

    journal_storage.save_entry(
        "Single entry", sample_analysis(7)
    )

    average = journal_storage.get_mood_average(
        today, today
    )

    assert average == 7.0


# T19: Calculate average with no entries
def test_empty_mood_average(setup_database):

    old_date = (
        date.today() - timedelta(days=10)
    ).isoformat()

    average = journal_storage.get_mood_average(
        old_date, old_date
    )

    assert average is None or average == 0.0


# T20: Restart application and verify persistence
def test_data_persistence_after_restart(setup_database):

    today = date.today().isoformat()

    journal_storage.save_entry(
        "Persistent journal entry",
        sample_analysis(9)
    )

    # Simulate application restart by initializing storage again
    journal_storage.initialize_storage()

    entries = journal_storage.get_entries_by_date(
        today, today
    )

    assert len(entries) == 1
    assert entries[0]["text"] == "Persistent journal entry"
