"""8章 コマンドラインの入口。"""
from __future__ import annotations

import argparse
import os
import sys
import webbrowser
from pathlib import Path

from .api import fetch_page_cards, fetch_titles, make_session
from .cache import load_or_fetch
from .graph import build_graph
from .render import render_pyvis
from .thumbs import attach_thumbnails


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        prog="scrapbox-graph", description="Scrapbox プロジェクトをグラフビューで描く"
    )
    ap.add_argument("project", help="プロジェクト名(scrapbox.io/<ここ>)")
    ap.add_argument("-o", "--output", type=Path, help="出力 HTML(既定: <project>-graph.html)")
    ap.add_argument("--sid", default=os.environ.get("COSENSE_SID"),
                    help="非公開プロジェクト用の connect.sid(環境変数 COSENSE_SID でも可)")
    ap.add_argument("--no-missing", action="store_true", help="空リンクを描かない")
    ap.add_argument("--no-images", action="store_true", help="サムネイルを使わない")
    ap.add_argument("--min-degree", type=int, default=0, help="リンク数がこれ未満のノードを隠す")
    ap.add_argument("--max-nodes", type=int, default=1500,
                    help="描くノードの上限。リンクの多い順に残す(0 で上限なし。既定 1500)")
    ap.add_argument("--cache-dir", type=Path, default=Path(".cache"))
    ap.add_argument("--refresh", action="store_true", help="キャッシュを無視して取り直す")
    ap.add_argument("--open", action="store_true", help="生成後にブラウザで開く")
    a = ap.parse_args(argv)

    s = make_session(a.sid)
    age = 0 if a.refresh else 3600
    cdir = a.cache_dir / a.project

    print("fetching titles ...", file=sys.stderr)
    titles = load_or_fetch(cdir / "titles.json", lambda: fetch_titles(s, a.project), age)
    g = build_graph(titles, include_missing=not a.no_missing, min_degree=a.min_degree,
                    max_nodes=a.max_nodes)
    if g.dropped:
        print(f"  {g.dropped} nodes omitted (--max-nodes {a.max_nodes})", file=sys.stderr)

    if not a.no_images:
        print("fetching thumbnails ...", file=sys.stderr)
        cards = load_or_fetch(cdir / "pages.json", lambda: fetch_page_cards(s, a.project), age)
        n = attach_thumbnails(g, cards)
        print(f"  {n} images", file=sys.stderr)

    out = a.output or Path(f"{a.project}-graph.html")
    render_pyvis(g, a.project, out)
    print(f"{len(g.nodes)} nodes, {len(g.edges)} links -> {out}", file=sys.stderr)
    if a.open:
        webbrowser.open(out.resolve().as_uri())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
