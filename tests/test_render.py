from scrapbox_graph.graph import build_graph
from scrapbox_graph.render import render_pyvis


def test_render_japanese_and_script_tag(tmp_path):
    titles = [{"title": "日本語ページ", "links": ["</script>危険"]}]
    out = tmp_path / "g.html"
    render_pyvis(build_graph(titles), "my-project", out)
    html = out.read_text(encoding="utf-8")
    assert "doubleClick" in html
    assert html.count("</script>危険") == 0  # JSON 内でエスケープされている
