# Real Threads Korean Copy Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Generate grounded Korean Threads product copy in 30–100 characters and 1–3 conversational sentences instead of long translated-sounding prose.

**Architecture:** Keep the existing product-context and Codex generation pipeline, but replace the long-copy contract at every generation and editing boundary. Extend deterministic style validation, shorten the safe fallback, and enrich the structured Threads reference library with recent patterns without storing copied post text.

**Tech Stack:** Python 3, FastAPI, Codex CLI subprocess integration, vanilla JavaScript, pytest, Node test runner

---

### Task 1: Lock the short-copy contract with failing tests

**Files:**
- Modify: `tests/test_codex_threads.py`
- Modify: `tests/test_writer.py`
- Modify: `tests/test_studio_ui_behavior.mjs`

**Step 1: Write failing prompt and normalization tests**

- Assert the Codex generation prompt contains `1~3문장` and `30~100자`.
- Assert the single and batch Korean editor prompts use the same limits.
- Assert normalization keeps no more than three sentences and 100 characters.

**Step 2: Write failing style tests**

```python
@pytest.mark.parametrize("copy", [
    "음료 타는 순간도 덜 분주하겠다.",
    "잠깐 물 마시기에도 흐름이 덜 끊길 듯해.",
    "투명한 윗부분이 눈에 들어온다.",
])
def test_style_checker_rejects_translated_ai_phrases(copy):
    assert _korean_review_style_issues(copy, allow_first_person=False)
```

**Step 3: Write a failing Stanley fallback regression test**

```python
def test_fallback_writes_short_stanley_shaker_copy():
    text = generate_threads_post(
        product_name="스탠리 바이탈라이즈 쉐이커 텀블러 591ml + 컨테이너 103ml 세트",
        product_url="https://link.coupang.com/a/example",
        product_facts=["쉐이커망", "103ml 컨테이너 포함", "손잡이 있음"],
        style="relatable_problem",
    )
    assert 30 <= len(text) <= 100
    assert 1 <= sentence_count(text) <= 3
    assert "컨테이너" in text or "가루" in text
```

**Step 4: Run focused tests and verify RED**

Run: `python3 -m pytest tests/test_codex_threads.py tests/test_writer.py -q && node --test tests/test_studio_ui_behavior.mjs`

Expected: failures showing the current 150–250 character and 3–5 sentence contract.

### Task 2: Apply one short-copy contract to Codex generation and editing

**Files:**
- Modify: `codex_coupang_workbench/codex_threads.py`
- Modify: `codex_coupang_workbench/static/app.js`

**Step 1: Change shared constants**

```python
THREADS_COPY_MIN_CHARS = 30
THREADS_COPY_MAX_CHARS = 100
THREADS_COPY_MIN_SENTENCES = 1
THREADS_COPY_MAX_SENTENCES = 3
```

**Step 2: Simplify generation instructions**

- Require one verified fact per copy.
- Replace the forced three-stage narrative with one reaction or situation plus one use.
- Remove instructions that encourage filling every sentence with a new situation.

**Step 3: Align both Korean editor prompts**

- Use 30–100 characters and 1–3 sentences.
- Tell the editor to delete filler instead of expanding short drafts.

**Step 4: Align the browser request prompt**

- Update `createCodexThreadsPrompt` in `static/app.js` so user-supplied prompt context cannot reintroduce the old long-copy contract.

**Step 5: Run focused tests and verify GREEN**

Run: `python3 -m pytest tests/test_codex_threads.py -q && node --test tests/test_studio_ui_behavior.mjs`

Expected: all focused prompt, editor, and normalizer tests pass.

### Task 3: Reject translated AI phrasing

**Files:**
- Modify: `codex_coupang_workbench/codex_threads.py`
- Test: `tests/test_codex_threads.py`

**Step 1: Add narrow Korean phrase patterns**

- Reject awkward future conjecture around `덜 분주하겠다`.
- Reject abstract `흐름이 끊긴다` phrasing in product copy.
- Reject canned visual conclusions such as `눈에 들어온다`, `존재감이 있다`, and `장면이 떠오른다`.

**Step 2: Keep concrete conversational usage valid**

Assert `가루 통 따로 안 챙겨도 되니까 운동 가방이 한결 단순해짐.` remains valid.

**Step 3: Run the checker tests**

Run: `python3 -m pytest tests/test_codex_threads.py -q`

Expected: all style tests pass.

### Task 4: Replace the long deterministic fallback

**Files:**
- Modify: `codex_coupang_workbench/writer.py`
- Test: `tests/test_writer.py`

**Step 1: Remove filler expansion**

- Delete the 150-character padding in `_fit_threads_fallback`.
- Cap fallback output at three sentences and 100 characters.

**Step 2: Add a grounded shaker path**

- For shaker/container facts, lead with the inconvenience of carrying powder separately.
- Mention only the verified container or shaker feature.

**Step 3: Shorten generic fallback families**

- Preserve product-category-specific situations.
- Select the first one or two concrete paragraphs instead of appending abstract conclusions.

**Step 4: Run fallback tests**

Run: `python3 -m pytest tests/test_writer.py -q`

Expected: all fallback variants satisfy the short-copy contract and safety checks.

### Task 5: Refresh structured Threads style references

**Files:**
- Modify: `codex_coupang_workbench/thread_references.json`
- Modify: `tests/test_thread_references.py`

**Step 1: Add recent public pattern summaries**

- Add structured patterns for short reaction-first, direct-use, and single-result posts observed in the current Threads feed.
- Store URL and paraphrased structural metadata only; do not store copied post text.

**Step 2: Update library contract tests**

- Assert the new URLs and required structure fields.
- Assert no record contains a raw post-body field.

**Step 3: Run reference tests**

Run: `python3 -m pytest tests/test_thread_references.py -q`

Expected: reference library loads and renders prompt lines successfully.

### Task 6: Full verification and service restart

**Files:**
- Stage production files and plan documents only.
- Leave test files unstaged per repository rules.

**Step 1: Run full verification**

Run: `python3 -m pytest -q`

Run: `node --test tests/*.mjs`

Run: `python3 -m compileall -q codex_coupang_workbench && node --check codex_coupang_workbench/static/app.js`

Expected: all commands exit 0.

**Step 2: Restart Studio**

Run: `python3 scripts/run_studio.py`

Expected: Studio starts on `http://127.0.0.1:8765` and `/api/health` reports `status=ok`.

**Step 3: Stage production changes**

Run: `git add codex_coupang_workbench/codex_threads.py codex_coupang_workbench/writer.py codex_coupang_workbench/static/app.js codex_coupang_workbench/thread_references.json docs/plans/2026-07-18-real-threads-korean-copy-design.md docs/plans/2026-07-18-real-threads-korean-copy.md`

Expected: implementation and design files are staged; tests remain unstaged. Do not commit or push without explicit approval.
