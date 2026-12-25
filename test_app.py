import pytest
from fastapi.testclient import TestClient

from app import HTTPException, app, reserve
from engine import Line, Work, quality, report

client = TestClient(app)
sample = dict(
    model="GPT-6.3 Astra",
    requests=100000,
    input=10000,
    output=1000,
    task="Chat",
    requirement=quality[2],
    repeated=0,
    delay=0,
)


def run(**kw):
    return report(Work(lines=[Line(**(sample | kw))]))


def test_base():
    assert run()["start"] == 12000


def test_switch():
    assert run()["bars"]["Model switch"] > 0


def test_cache():
    assert run(repeated=80)["bars"]["Caching"] > 0


def test_batch():
    assert run(delay=100)["bars"]["Batch / background"] > 0


def test_exclusive(monkeypatch):
    import engine

    monkeypatch.setattr(
        engine, "rates", {sample["model"]: engine.rates[sample["model"]]}
    )
    assert run(delay=100, repeated=90)["cost"] == 7200
    assert run(delay=100, repeated=90)["bars"]["Caching"] == 0


def test_reconcile():
    r = run(delay=40, repeated=80)
    assert sum(r["bars"].values()) == pytest.approx(r["save"])


def test_prefix():
    assert run(repeated=1)["bars"]["Caching"] == 0


def test_multiple():
    assert report(Work(lines=[Line(**sample)] * 2))["start"] == 24000


@pytest.mark.parametrize(
    "bad",
    [
        {"task": "unknown"},
        {"requests": -1},
        {"model": "invented"},
        {"delay": 101},
        {"output": "1"},
    ],
)
def test_invalid_ai(bad):
    with pytest.raises(ValueError):
        Work.model_validate({"lines": [sample | bad]})


def test_limit(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE", str(tmp_path / "test.db"))
    reserve("day", 1)
    with pytest.raises(HTTPException):
        reserve("day", 1)


def test_share(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE", str(tmp_path / "test.db"))
    path = client.post("/reports", json={"lines": [sample]}).json()["url"]
    assert "GPT-6.3 Astra" in client.get(path).text
    assert client.get(path.replace("/r/", "/image/")).content.startswith(b"\x89PNG")


def test_routing():
    r = run(model="GPT OSS 120B", task="Chat", output=4000, requirement=quality[1])
    assert r["bars"]["Routing"] > 0


def test_draft_provenance():
    from app import Intake

    data = Intake.model_validate({"lines": [sample | {"inferred": ["input"]}]})
    assert data.lines[0].inferred == ["input"]


def test_missing_provenance():
    from app import Intake

    with pytest.raises(ValueError):
        Intake.model_validate({"lines": [sample]})
