"""3章 Scrapbox (Cosense) の API からデータを取得する。"""
from __future__ import annotations

import time
from urllib.parse import quote

import requests
from requests.adapters import HTTPAdapter
from urllib3.util import Retry

BASE = "https://scrapbox.io/api"


def make_session(sid: str | None = None) -> requests.Session:
    """リトライ付きの Session を作る。sid は非公開プロジェクト用の connect.sid。"""
    s = requests.Session()
    s.headers["User-Agent"] = "scrapbox-graph/0.1"
    if sid:
        s.cookies.set("connect.sid", sid, domain="scrapbox.io")
    retry = Retry(
        total=5,
        backoff_factor=1.0,  # 1, 2, 4, 8... 秒待つ
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
        respect_retry_after_header=True,
    )
    s.mount("https://", HTTPAdapter(max_retries=retry))
    return s


def fetch_titles(s: requests.Session, project: str, wait: float = 0.3) -> list[dict]:
    """全ページの title と links を取得する。"""
    url = f"{BASE}/pages/{quote(project)}/search/titles"
    pages: list[dict] = []
    following: str | None = None
    while True:
        params = {"followingId": following} if following else None
        r = s.get(url, params=params, timeout=30)
        r.raise_for_status()
        batch = r.json()
        pages.extend(batch)
        following = r.headers.get("X-Following-Id")
        if not following or not batch:
            break
        time.sleep(wait)
    return pages


def fetch_page_cards(s: requests.Session, project: str, wait: float = 0.3) -> list[dict]:
    """ページ一覧(サムネイル URL の image を含む)を取得する。"""
    url = f"{BASE}/pages/{quote(project)}"
    cards: list[dict] = []
    skip, limit = 0, 1000
    while True:
        r = s.get(url, params={"skip": skip, "limit": limit}, timeout=30)
        r.raise_for_status()
        data = r.json()
        batch = data.get("pages", [])
        cards.extend(batch)
        skip += len(batch)
        if not batch or skip >= data.get("count", 0):
            break
        time.sleep(wait)
    return cards
