"""7章 pyvis で HTML に描画する(方式A)。"""
from __future__ import annotations

import json
from pathlib import Path

from pyvis.network import Network

from .graph import Graph

# ダブルクリックで Scrapbox のページを開くための追加スクリプト。
# pyvis が生成する HTML には、グローバル変数 network と nodes がある。
_DBLCLICK_JS = """
<script>
// 配置が落ち着いたら物理演算を止めて、ブラウザの負荷を下げる
network.once("stabilizationIterationsDone", function () {
  network.setOptions({ physics: { enabled: false } });
});
network.on("doubleClick", function (p) {
  if (!p.nodes.length) return;
  var n = nodes.get(p.nodes[0]);
  window.open("https://scrapbox.io/" + encodeURIComponent(%s) + "/" + encodeURIComponent(n.label), "_blank");
});
</script>
"""


def render_pyvis(g: Graph, project: str, out: Path) -> None:
    net = Network(
        height="100vh",
        width="100%",
        directed=True,
        bgcolor="#1e1e1e",
        font_color="#dddddd",
        cdn_resources="in_line",  # JS を HTML に埋め込み、オフラインでも開けるようにする
    )
    for n in g.nodes.values():
        size = 10 + min(20, n.degree**0.5 * 3)
        if n.image:
            net.add_node(n.id, label=n.label, title=n.label, shape="circularImage",
                         image=n.image, size=size, borderWidth=1, color="#888888")
        else:
            net.add_node(n.id, label=n.label, title=n.label, shape="dot", size=size * 0.8,
                         color="#aaaaaa" if n.exists else "#666666")
    for s, t in g.edges:
        net.add_edge(s, t, color="#555555", width=1)
    net.force_atlas_2based(gravity=-60, spring_length=120)
    net.options.physics.stabilization.iterations = 200  # 既定の 1000 回では大きいグラフで重い

    html = net.generate_html()
    html = html.replace("</body>", _DBLCLICK_JS % json.dumps(project) + "</body>")
    # pyvis の write_html は Windows で cp932 になり日本語で失敗することがあるので、自分で UTF-8 で書く
    out.write_text(html, encoding="utf-8")
