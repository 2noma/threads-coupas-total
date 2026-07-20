from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit


REFERENCE_PATH = Path(__file__).with_name("thread_references.json")
REQUIRED_FIELDS = (
    "id",
    "url",
    "opening_pattern",
    "flow",
    "tone",
    "layout",
    "engagement_driver",
    "avoid",
)


class ThreadReferenceError(RuntimeError):
    pass


def load_thread_references(path: str | Path = REFERENCE_PATH) -> tuple[dict[str, str], ...]:
    source = Path(path)
    try:
        payload: Any = json.loads(source.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ThreadReferenceError(f"Threads 참고 목록을 읽지 못했습니다: {exc}") from exc
    if not isinstance(payload, list):
        raise ThreadReferenceError("Threads 참고 목록은 JSON 배열이어야 합니다")

    references: list[dict[str, str]] = []
    seen_ids: set[str] = set()
    seen_urls: set[str] = set()
    for index, item in enumerate(payload):
        if not isinstance(item, dict):
            raise ThreadReferenceError(f"Threads 참고 항목 {index + 1}은 객체여야 합니다")
        reference: dict[str, str] = {}
        for field in REQUIRED_FIELDS:
            value = item.get(field)
            if not isinstance(value, str) or not value.strip():
                raise ThreadReferenceError(
                    f"Threads 참고 항목 {index + 1}의 {field} 값이 비어 있습니다"
                )
            reference[field] = value.strip()
        parsed = urlsplit(reference["url"])
        if parsed.scheme != "https" or parsed.hostname not in {"threads.com", "www.threads.com"}:
            raise ThreadReferenceError(
                f"Threads 참고 항목 {index + 1}의 URL이 올바르지 않습니다"
            )
        if reference["id"] in seen_ids or reference["url"] in seen_urls:
            raise ThreadReferenceError("Threads 참고 목록에 중복 항목이 있습니다")
        seen_ids.add(reference["id"])
        seen_urls.add(reference["url"])
        references.append(reference)
    return tuple(references)


def thread_reference_prompt_lines(
    reference_ids: tuple[str, ...] | list[str] | None = None,
) -> list[str]:
    references = load_thread_references()
    if reference_ids is not None:
        references_by_id = {
            reference["id"]: reference for reference in references
        }
        references = tuple(
            references_by_id[reference_id]
            for reference_id in reference_ids
            if reference_id in references_by_id
        )
    return [
        (
            f"- [{reference['id']}] 첫 문장: {reference['opening_pattern']} "
            f"전개: {reference['flow']} 말투: {reference['tone']} "
            f"배치: {reference['layout']} 반응 요인: {reference['engagement_driver']} "
            f"주의: {reference['avoid']}"
        )
        for reference in references
    ]
