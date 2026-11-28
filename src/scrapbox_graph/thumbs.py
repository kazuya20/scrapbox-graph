"""6章 サムネイル画像の URL をノードに割り当てる(方式A: URL を直接参照)。

HTML にはURLを書くだけなので、画像はブラウザが表示のたびに読み込む。
非公開プロジェクトの scrapbox.io/files/... の画像は表示されないことがある。
その場合は、縮小して埋め込む方式B(教材6章)に差し替える。
"""
from __future__ import annotations

import re

from .graph import Graph, norm

# Gyazo の URL(/raw は原寸)を、縮小版の URL に置き換えるための正規表現
_GYAZO = re.compile(r"^https://(?:i\.)?gyazo\.com/([0-9a-f]{32})(?:/[^?#]*)?(?:\.\w+)?$")


def small_url(url: str, size: int = 120) -> str:
    """Gyazo の画像なら縮小版の URL を返す。それ以外はそのまま返す。"""
    m = _GYAZO.match(url)
    return f"https://gyazo.com/{m.group(1)}/max_size/{size}" if m else url


def attach_thumbnails(g: Graph, cards: list[dict]) -> int:
    """cards(/api/pages の結果)の image を、対応するノードに入れる。割り当てた数を返す。"""
    count = 0
    for c in cards:
        nid = norm(c["title"])
        if c.get("image") and nid in g.nodes:
            g.nodes[nid].image = small_url(c["image"])
            count += 1
    return count
