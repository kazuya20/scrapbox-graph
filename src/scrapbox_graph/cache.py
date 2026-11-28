"""4章 取得結果を JSON ファイルにキャッシュする。"""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, Callable


def load_or_fetch(path: Path, fetch: Callable[[], Any], max_age: float = 3600) -> Any:
    """path が max_age 秒以内に作られていれば読み、古ければ fetch() して保存する。"""
    if path.exists() and time.time() - path.stat().st_mtime < max_age:
        return json.loads(path.read_text(encoding="utf-8"))
    data = fetch()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)  # 途中で落ちても壊れたファイルが残らない
    return data
