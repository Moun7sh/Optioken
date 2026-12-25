# Checks

Run python -m pytest -q. All cases live in test_app.py. Invalid input runs five variants.

- run — return report(Work(lines=[Line(**sample | kw)]))
- test_base — assert run()['start'] == 12000
- test_switch — assert run()['bars']['Model switch'] > 0
- test_cache — assert run(repeated=80)['bars']['Caching'] > 0
- test_batch — assert run(delay=100)['bars']['Batch / background'] > 0
- test_exclusive — assert run(delay=100, repeated=90)['bars']['Caching'] == 0
- test_reconcile — assert sum(r['bars'].values()) == pytest.approx(r['save'])
- test_prefix — assert run(repeated=1)['bars']['Caching'] == 0
- test_multiple — assert report(Work(lines=[Line(**sample)] * 2))['start'] == 24000
- test_invalid_ai — with pytest.raises(ValueError):
    Work.model_validate({'lines': [sample | bad]})
- test_limit — with pytest.raises(HTTPException):
    reserve('day', 1)
- test_share — assert client.get(path.replace('/r/', '/image/')).content.startswith(b'\x89PNG')
- test_routing — assert r['bars']['Routing'] > 0
- test_draft_provenance — assert data.lines[0].inferred == ['input']
- test_missing_provenance — with pytest.raises(ValueError):
    Intake.model_validate({'lines': [sample]})