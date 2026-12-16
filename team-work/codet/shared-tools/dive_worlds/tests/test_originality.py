from dive_worlds import data as D
from dive_worlds.generator import generate
from dive_worlds.originality import BANNED_TERMS, find_banned, scan


def test_static_tables_are_clean():
    for table in (D.THEMES, D.ARCHETYPES, D.KEYWORDS, D.WATCHER_TITLES, D.LIGHTING, D.HIDDEN_CONDITIONS, D.MESSAGE_STYLES):
        assert scan(table) == []


def test_generated_worlds_are_clean():
    for th in sorted(D.THEMES):
        for rk in ("E", "B", "S"):
            assert scan(generate(seed=77, rank=rk, theme=th)) == []


def test_word_boundaries():
    assert find_banned("Welcome to Aincrad") == ["aincrad"]
    assert find_banned("the .hack games") == [".hack"]
    assert find_banned("a hackathon at the arcade") == []
    assert find_banned("Kite Archer and a paper kite") == []      # ordinary word, deliberately not banned
    assert find_banned("A SHADOW MONARCH appears") == ["shadow monarch"]
    assert find_banned("nazarickish") == []


def test_ban_list_covers_every_studied_work():
    joined = " | ".join(BANNED_TERMS)
    for t in ("sword art online", "solo leveling", "tower of god", "omniscient reader", "log horizon", "han jihan",
              "nazarick", ".hack", "shangri-la frontier", "mushoku tensei"):
        assert t in joined
