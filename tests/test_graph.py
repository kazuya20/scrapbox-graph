from scrapbox_graph.graph import build_graph
from scrapbox_graph.thumbs import attach_thumbnails, small_url

TITLES = [
    {"title": "Alice", "links": ["Bob", "Carol Smith"]},
    {"title": "Bob", "links": ["alice"]},  # 大文字小文字の揺れ
]


def test_normalize_and_missing():
    g = build_graph(TITLES)
    assert set(g.nodes) == {"alice", "bob", "carol_smith"}
    assert not g.nodes["carol_smith"].exists
    assert ("bob", "alice") in g.edges
    assert g.nodes["alice"].degree == 3


def test_no_missing():
    g = build_graph(TITLES, include_missing=False)
    assert "carol_smith" not in g.nodes


def test_attach_thumbnails():
    g = build_graph(TITLES)
    n = attach_thumbnails(g, [{"title": "Alice", "image": "https://gyazo.com/x/raw"},
                              {"title": "Bob", "image": None}])
    assert n == 1
    assert g.nodes["alice"].image == "https://gyazo.com/x/raw"  # Gyazo の ID の形でなければそのまま


def test_small_url():
    gid = "f57c2b1268fc0d3955abdd7d16607328"
    assert small_url(f"https://gyazo.com/{gid}/raw") == f"https://gyazo.com/{gid}/max_size/120"
    assert small_url("https://i.ytimg.com/vi/x/mqdefault.jpg") == "https://i.ytimg.com/vi/x/mqdefault.jpg"


def test_max_nodes():
    g = build_graph(TITLES, max_nodes=2)
    assert len(g.nodes) == 2 and g.dropped == 1
    assert "alice" in g.nodes
