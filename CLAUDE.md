# CLAUDE.md

이 파일은 Claude Code(claude.ai/code)가 이 저장소에서 작업할 때 참고하는 가이드입니다.

## 프로젝트 개요

OCR 기반 영수증 지출 관리 앱. 사용자가 영수증 이미지/PDF를 업로드하면 Upstage Vision LLM(LangChain 경유)이 구조화된 데이터를 추출하고, 결과를 JSON 파일에 저장한 뒤 React 대시보드에 표시합니다.

## 개발 명령어

### 백엔드 (FastAPI)
```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 개발 서버 실행 (http://localhost:8000, Swagger: /docs)
uvicorn main:app --reload
```

### 프론트엔드 (React + Vite)
```bash
cd frontend
npm install

# 개발 서버: http://localhost:5173
npm run dev

# 프로덕션 빌드 → frontend/dist/
npm run build
```

## 환경 변수

| 변수명 | 위치 | 용도 |
|---|---|---|
| `UPSTAGE_API_KEY` | backend `.env` / Vercel | Upstage Vision LLM 인증 |
| `VITE_API_BASE_URL` | frontend `.env` / Vercel 빌드 | Vite 빌드 시 주입되는 백엔드 기본 URL |
| `DATA_FILE_PATH` | backend `.env` / Vercel | `expenses.json` 경로; Vercel에서는 `/tmp/expenses.json` 사용 |

## 아키텍처

```
receipt-tracker/
├── backend/
│   ├── main.py                   # FastAPI 앱, CORS, 라우터 등록, 정적 파일 서빙
│   ├── routers/
│   │   ├── upload.py             # POST /api/upload — 파일 유효성 검사 + OCR
│   │   ├── expenses.py           # GET/PUT/DELETE /api/expenses/{id} — CRUD + 날짜 필터
│   │   └── summary.py            # GET /api/summary — 합계 및 카테고리 통계
│   └── services/
│       ├── ocr_service.py        # 이미지/PDF → Base64 → LangChain → Upstage → 파싱된 JSON
│       └── storage_service.py    # expenses.json 로드/추가/저장
├── frontend/
│   └── src/
│       ├── api/axios.js          # VITE_API_BASE_URL을 사용하는 Axios 인스턴스
│       ├── pages/                # Dashboard, UploadPage, ExpenseDetail
│       └── components/           # DropZone, ParsePreview, ExpenseCard, SummaryCard, FilterBar, Toast, Modal
├── data/expenses.json            # 파일 기반 저장소 (추가 전용, UUID + ISO 타임스탬프)
└── vercel.json                   # 프론트엔드: @vercel/static-build, 백엔드: @vercel/python + Mangum
```

**요청 흐름**: React 업로드 → `POST /api/upload` → `ocr_service`가 파일 전처리 → LangChain 체인이 Upstage Vision LLM 호출 → 추출된 JSON을 사용자 미리보기/수정용으로 반환 → `POST /api/expenses`로 `expenses.json`에 추가 저장.

**영속성 주의사항**: Vercel 서버리스 컨테이너의 `/tmp`는 휘발성이므로, 프론트엔드도 `localStorage`에 데이터를 백업으로 미러링합니다.

## 주요 패턴

- OCR 파싱은 LangChain 체인 사용; `langchain-upstage` 패키지가 Vision LLM 연동을 담당합니다.
- PDF 업로드는 OCR 전에 `pdf2image`(Poppler 필요)로 이미지로 변환됩니다.
- `ParsePreview` 컴포넌트를 통해 사용자가 저장 전 OCR 결과를 수정할 수 있습니다.
- 파일 크기 제한: 10MB; 허용 MIME 타입은 `routers/upload.py`에서 검증합니다.
- 카테고리 뱃지는 `Badge.jsx`에 정의된 TailwindCSS 색상 매핑을 사용합니다.

### 나의 git username은 ssunnykku입니다.