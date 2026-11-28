"""5章 ページ一覧からノードとエッジを組み立てる。"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field


def norm(title: str) -> str:
    """Scrapbox のリンクは大文字小文字と、空白と _ を区別しない。"""
    return title.strip().lower().replace(" ", "_")


@dataclass
class Node:
    id: str
    label: str
    exists: bool = True  # False なら空リンク(まだページがない)
    image: str | None = None  # 6章で埋める
    degree: int = 0


@dataclass
class Graph:
    nodes: dict[str, Node] = field(default_factory=dict)
    edges: set[tuple[str, str]] = field(default_factory=set)
    dropped: int = 0  # max_nodes で省いたノードの数

    def to_json(self) -> dict:
        return {
            "nodes": [asdict(n) for n in self.nodes.values()],
            "links": [{"source": s, "target": t} for s, t in sorted(self.edges)],
        }


def build_graph(
    titles: list[dict],
    include_missing: bool = True,
    min_degree: int = 0,
    max_nodes: int = 0,
) -> Graph:
    g = Graph()
    for p in titles:
        g.nodes[norm(p["title"])] = Node(id=norm(p["title"]), label=p["title"])

    for p in titles:
        src = norm(p["title"])
        for link in p.get("links", []):
            dst = norm(link)
            if dst == src:
                continue
            if dst not in g.nodes:
                if not include_missing:
                    continue
                g.nodes[dst] = Node(id=dst, label=link, exists=False)
            g.edges.add((src, dst))

    for s, t in g.edges:
        g.nodes[s].degree += 1
        g.nodes[t].degree += 1

    if min_degree:
        keep = {k for k, n in g.nodes.items() if n.degree >= min_degree}
        g.nodes = {k: n for k, n in g.nodes.items() if k in keep}
        g.edges = {(s, t) for s, t in g.edges if s in keep and t in keep}

    # ノードが多すぎるとブラウザが重くなるので、リンクの多い順に max_nodes 個だけ残す
    if max_nodes and len(g.nodes) > max_nodes:
        top = sorted(g.nodes.values(), key=lambda n: n.degree, reverse=True)[:max_nodes]
        keep = {n.id for n in top}
        g.dropped = len(g.nodes) - len(keep)
        g.nodes = {k: n for k, n in g.nodes.items() if k in keep}
        g.edges = {(s, t) for s, t in g.edges if s in keep and t in keep}
    return g
