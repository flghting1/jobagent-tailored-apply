from __future__ import annotations

import json
from typing import Any

from jobagent.drivers.boss import create_driver


def fetch_liepin_job_detail(url: str, wait_seconds: int = 8) -> dict[str, Any]:
    driver = create_driver(platform="liepin")
    open_result = driver.open_url_in_new_tab(url, wait_seconds=wait_seconds)

    js = r"""
    (function(){
      const body = document.body ? (document.body.innerText || "") : "";
      const title = document.title || "";
      const href = location.href || "";

      const blocks = Array.from(document.querySelectorAll('div, section, article'))
        .map(el => (el.innerText || '').trim())
        .filter(t => t.length > 80)
        .slice(0, 20);

      return JSON.stringify({
        title: title,
        href: href,
        body_text: body,
        summary_blocks: blocks
      });
    })()
    """

    result = driver._exec_js(js)

    payload: dict[str, Any] = {
        "ok": bool(open_result.get("ok")),
        "open_result": open_result,
        "title": "",
        "url": url,
        "body_text": "",
        "summary_blocks": [],
    }

    if isinstance(result, dict) and "raw" in result:
        try:
            parsed = json.loads(result["raw"])
            if isinstance(parsed, dict):
                payload["title"] = parsed.get("title", "") or ""
                payload["url"] = parsed.get("href", "") or url
                payload["body_text"] = parsed.get("body_text", "") or ""
                payload["summary_blocks"] = parsed.get("summary_blocks", []) or []
        except Exception as exc:
            payload["error"] = f"detail_parse_failed: {exc}"
    else:
        payload["error"] = "detail_js_failed"

    return payload
