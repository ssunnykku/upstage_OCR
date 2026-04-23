#!/usr/bin/env python3
"""
PRD 자동 동기화 훅 스크립트
Edit/Write 툴로 코드 파일이 변경될 때 관련 PRD Phase를 감지하여 Claude에게 알림을 출력합니다.
"""
import json
import sys
import os

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CODE_EXTENSIONS = {".py", ".js", ".jsx", ".ts", ".tsx"}

SKIP_PATTERNS = [
    "PRD_", "CLAUDE.md", "prd_sync_hook", "requirements.txt",
    "venv/", "venv\\", "node_modules/", "node_modules\\",
    "__pycache__", ".git/", ".git\\", "memory/", "memory\\",
    ".claude/", ".claude\\",
]

# 파일 경로 키워드 → PRD Phase 매핑
PHASE_MAP = [
    (["main.py"],                                      "Phase 2 — 2-1. FastAPI 앱 뼈대"),
    (["storage_service"],                              "Phase 2 — 2-2. 스토리지 서비스"),
    (["ocr_service"],                                  "Phase 2 — 2-3. OCR 서비스"),
    (["routers/upload", "routers\\upload"],            "Phase 2 — 2-4. 업로드 라우터"),
    (["routers/expenses", "routers\\expenses"],        "Phase 3 — 3-1. 지출 CRUD 라우터"),
    (["routers/summary", "routers\\summary"],          "Phase 3 — 3-2. 통계 라우터"),
    (["axios"],                                        "Phase 4 — Axios 인스턴스"),
    (["app.jsx", "app.tsx", "main.jsx", "main.tsx"],   "Phase 4 — React 라우팅"),
    (["header"],                                       "Phase 5 — 5-1. 공통 컴포넌트 (Header)"),
    (["toast"],                                        "Phase 5 — 5-1. 공통 컴포넌트 (Toast)"),
    (["badge"],                                        "Phase 5 — 5-1. 공통 컴포넌트 (Badge)"),
    (["dropzone"],                                     "Phase 5 — 5-2. DropZone"),
    (["progressbar"],                                  "Phase 5 — 5-2. ProgressBar"),
    (["parsepreview"],                                 "Phase 5 — 5-2. ParsePreview"),
    (["uploadpage"],                                   "Phase 5 — 5-3. UploadPage"),
    (["summarycard"],                                  "Phase 6 — 6-1. SummaryCard"),
    (["filterbar"],                                    "Phase 6 — 6-1. FilterBar"),
    (["expensecard"],                                  "Phase 6 — 6-1. ExpenseCard"),
    (["dashboard"],                                    "Phase 6 — 6-2. Dashboard"),
    (["modal"],                                        "Phase 7 — 7-1. Modal"),
    (["receiptimage"],                                 "Phase 7 — 7-2. ReceiptImage"),
    (["editform"],                                     "Phase 7 — 7-3. EditForm"),
    (["expensedetail"],                                "Phase 7 — 7-4. ExpenseDetail"),
]


def should_trigger(file_path: str) -> bool:
    if not file_path:
        return False
    fp = file_path.replace("\\", "/")
    if any(p.replace("\\", "/") in fp for p in SKIP_PATTERNS):
        return False
    _, ext = os.path.splitext(file_path)
    return ext.lower() in CODE_EXTENSIONS


def detect_phase(file_path: str) -> str | None:
    fp_lower = file_path.replace("\\", "/").lower()
    for keywords, phase in PHASE_MAP:
        if any(kw.replace("\\", "/").lower() in fp_lower for kw in keywords):
            return phase
    return None


def main():
    try:
        raw = sys.stdin.read().strip()
        if not raw:
            sys.exit(0)
        data = json.loads(raw)
    except Exception:
        sys.exit(0)

    tool_name = data.get("tool_name", "")
    tool_input = data.get("tool_input", {})

    if tool_name not in ("Edit", "Write"):
        sys.exit(0)

    file_path = tool_input.get("file_path", "")
    if not should_trigger(file_path):
        sys.exit(0)

    cwd = os.getcwd().replace("\\", "/")
    rel_path = file_path.replace("\\", "/").replace(cwd + "/", "")

    phase = detect_phase(rel_path)
    phase_str = f"\n관련 Phase: **{phase}**" if phase else ""

    print(
        f"[PRD 자동 동기화] `{rel_path}` 파일이 변경되었습니다.{phase_str}\n"
        f"PRD_영수증_지출관리앱.md 의 해당 Phase 작업 상태(✅/⬜)와 완료 기준 체크박스([x]/[ ])를 업데이트하세요."
    )


if __name__ == "__main__":
    main()
