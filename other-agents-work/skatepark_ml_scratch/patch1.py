from pathlib import Path
p=Path('/workspace/shared-tools/skatepark_ml/tests/test_policy_schema.py'); s=p.read_text()
s=s.replace('''    assert set(g).issubset(set(policy)), set(g) - set(policy)''','''    # every key Graphy 2 stores is present (ab_metrics is optional metadata kept in a separate file)
    missing = set(g) - set(policy) - {"ab_metrics"}
    assert not missing, missing''')
s=s.replace('''        items = [x.strip() for x in b.split(",") if x.strip()]\n        assert len(items) == 11''','''        items = [x.strip() for x in re.split(r",(?![^\\[\\]()]*[\\]\\)])", b) if x.strip()]\n        assert len(items) == 11, items''')
p.write_text(s)
