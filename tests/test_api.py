from scrapbox_graph.api import fetch_page_cards, fetch_titles


class FakeResp:
    def __init__(self, body, headers=None):
        self._body, self.headers = body, headers or {}

    def raise_for_status(self):
        pass

    def json(self):
        return self._body


class FakeSession:
    def __init__(self, responses):
        self.responses, self.calls = responses, 0

    def get(self, url, params=None, timeout=None):
        r = self.responses[self.calls]
        self.calls += 1
        return r


def test_titles_paging_stops():
    s = FakeSession([
        FakeResp([{"title": "a"}], {"X-Following-Id": "id1"}),
        FakeResp([{"title": "b"}]),
    ])
    assert [p["title"] for p in fetch_titles(s, "x", wait=0)] == ["a", "b"]
    assert s.calls == 2


def test_cards_paging_stops():
    s = FakeSession([
        FakeResp({"count": 2, "pages": [{"title": "a"}]}),
        FakeResp({"count": 2, "pages": [{"title": "b"}]}),
    ])
    assert len(fetch_page_cards(s, "x", wait=0)) == 2
