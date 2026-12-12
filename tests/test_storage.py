from council.storage import HistoryStore
from council.schemas import DeliberationResult

def test_store_round_trip(tmp_path):
    store = HistoryStore(str(tmp_path / "history.db"))
    result = DeliberationResult(id="abc", question="A sufficiently long question?",
        answer="Test answer", confidence=.7, consensus_level=.6, dissent=[],
        contributions=[], provider="mock", rounds=1)
    store.save(result)
    assert store.get("abc").answer == "Test answer"
    assert store.list()[0]["id"] == "abc"
