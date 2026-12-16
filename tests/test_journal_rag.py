import pytest

import journal_storage as storage


@pytest.fixture
def setup_storage(tmp_path, monkeypatch):

    # Use temporary database locations
    monkeypatch.setattr(
        storage, "DB_PATH",
        str(tmp_path / "journal.db")
    )

    monkeypatch.setattr(
        storage, "CHROMA_PATH",
        str(tmp_path / "chroma_db")
    )

    # Reset global vector store
    monkeypatch.setattr(storage, "vector_store", None)

    storage.initialize_storage()

    return storage


@pytest.fixture
def exam_entry():
    return {
        "summary": "Feeling anxious about upcoming exams.",
        "mood_score": 3,
        "mood": "sad",
        "emotions": ["stress", "anxiety", "fear"],
        "key_themes": ["exams", "academic pressure"],
        "sentiment": "negative"
    }

def test_exam_entry_indexed(setup_storage, exam_entry):

    storage.save_entry(
        "I am extremely stressed about my upcoming exams.",
        exam_entry
    )

    results = storage.search_journal("exam stress")

    assert len(results) > 0

    assert any(
        "exams" in doc.page_content.lower()
        for doc in results
    )