# game-deals — 효율주의 무료·초특가 게임 달력

- 공개 주소(GitHub Pages): https://promptdeskkr-cmd.github.io/game-deals/
- **게임 달력**: https://promptdeskkr-cmd.github.io/game-deals/index.html
- **최적화 가이드**: https://promptdeskkr-cmd.github.io/game-deals/optimize.html
- **GPU 비교**: https://promptdeskkr-cmd.github.io/game-deals/gpu.html
- **내 PC 구동 진단**: https://promptdeskkr-cmd.github.io/game-deals/pc-check.html
- 저장소: `https://github.com/promptdeskkr-cmd/game-deals` (`main`, GitHub Pages, `.nojekyll`)

## 파일

| 파일 | 역할 |
| --- | --- |
| `index.html` | 무료·초특가 게임 달력 (수동·자동 갱신 페이지) |
| `optimize.html` | 게임·윈도우 최적화 가이드 (정적 페이지 · 매일 자동 갱신 대상 아님) |
| `gpu.html` | GPU 성능·가성비 비교 (정적 페이지 · 매일 자동 갱신 대상 아님) |
| `pc-check.html` | 내 PC 게임 구동 진단 — 게임 공식 요구 사양과 부품 비교 (정적 페이지 · 매일 자동 갱신 대상 아님) |
| `data/hardware.json` | `pc-check.html`의 CPU·GPU 벤치마크 배열을 추출한 기준 데이터 (수집기·검증용, UI는 페이지 내 배열 사용) |
| `data/games.json` | 검증된 게임 6종(seed) + 자동 수집 신규 게임 요구 사양 (Steam Store 공식 Windows 표만, 전체 판정 가능한 게임만) |
| `data/requirements-catalog.json` | 부분 진단 게임 요구 사양 자료 (Steam 공식 표에서 확인한 항목만, 전체 구동 판정 아님) |
| `data/game-index.json` | Steam App ID → 진단 게임 key 연결표 (달력 모달의 `pc-check.html?game=<key>` 자동 링크용, 전체·부분 진단 모두 포함) |
| `data/needs_review.json` | 자동 등록하지 않은 예외(수동 확인 대상) 기록 — `state: partial`은 부분 진단 등록, `state: manual`은 미확인 예외 |
| `scripts/` | Python 표준 라이브러리만 쓰는 게임 요구 사양 수집기 (`collect_games.py`, `install_seed.py`, `parse_requirements.py`, `requirements_catalog.py`, `reprocess_cache.py`, `legacy.py`, `common.py`) |
| `web/diagnosis-loader.js` | `pc-check.html`에서 `data/games.json`의 신규 게임만 검증 후 추가 (기존 6종은 페이지 내 데이터 유지) |
| `web/partial-diagnosis.js` | `pc-check.html` 아래쪽에 별도 **추가 게임 · 부분 진단** 섹션 추가 (`data/requirements-catalog.json` 검증 후 표시, 전체 구동 판정 보류 문구) |
| `web/diagnosis-link.js` | `index.html` 상세 모달에서 Steam App ID 정확 일치 시 `pc-check.html?game=<key>` 링크 제공 |
| `tests/` | 오프라인 단위 테스트 (`python3 -m unittest discover -s tests -v` 30건, `node tests/test_web.cjs` 8 assertions, `node tests/test_partial_web.cjs` 13 assertions, 실브라우저 `node tests/browser-test.cjs <경로>`) |
| `.nojekyll` | GitHub Pages Jekyll 처리 비활성화 |
| `README.md` | 이 문서 (보존 규칙) |

## 네 페이지가 공유하는 것

1. **공통 상단 이동 메뉴** — 네 페이지의 `<body>` → `<div class="wrap">` 바로 아래에 같은 마크업으로 둔다. (4개 링크: 게임 달력 · 최적화 가이드 · GPU 비교 · 내 PC 구동 진단)
   - `index.html`:
     ```html
     <nav class="site-nav" aria-label="사이트 이동">
       <a href="./index.html" aria-current="page">게임 달력</a>
       <a href="./optimize.html">최적화 가이드</a>
       <a href="./gpu.html">GPU 비교</a>
       <a href="./pc-check.html">내 PC 구동 진단</a>
     </nav>
     ```
   - `optimize.html`:
     ```html
     <nav class="site-nav" aria-label="사이트 이동">
       <a href="./index.html">게임 달력</a>
       <a href="./optimize.html" aria-current="page">최적화 가이드</a>
       <a href="./gpu.html">GPU 비교</a>
       <a href="./pc-check.html">내 PC 구동 진단</a>
     </nav>
     ```
   - `gpu.html`:
     ```html
     <nav class="site-nav" aria-label="사이트 이동">
       <a href="./index.html">게임 달력</a>
       <a href="./optimize.html">최적화 가이드</a>
       <a href="./gpu.html" aria-current="page">GPU 비교</a>
       <a href="./pc-check.html">내 PC 구동 진단</a>
     </nav>
     ```
   - `pc-check.html`:
     ```html
     <nav class="site-nav" aria-label="사이트 이동">
       <a href="./index.html">게임 달력</a>
       <a href="./optimize.html">최적화 가이드</a>
       <a href="./gpu.html">GPU 비교</a>
       <a href="./pc-check.html" aria-current="page">내 PC 구동 진단</a>
     </nav>
     ```
   - 스타일은 네 파일의 `<style>` 안 `.site-nav` 블록(동일 내용)이다. 현재 페이지 링크에만 `aria-current="page"`. 390px 모바일에서 4개 링크가 넘치지 않도록 `.site-nav { flex-wrap: wrap }` + `@media (max-width: 520px)` 간격 축소 규칙이 함께 들어 있다.
2. **다크 모드 (`gdc_theme`)** — `localStorage.getItem("gdc_theme")` 값 `"light"` / `"dark"` 를 네 페이지가 함께 읽고 쓴다.
   - 테마는 `<html data-theme="light|dark">` 속성으로 적용하고, 저장값이 없으면 `prefers-color-scheme` 을 따른다.
   - 네 페이지 모두 히어로 안의 `#theme-toggle` 버튼으로 토글하며, `optimize.html`·`gpu.html`·`pc-check.html` 은 첫 페인트 전에 저장값을 적용하는 인라인 스크립트가 `<head>` 에 있다.
   - CSS 변수 토큰(`:root`, `:root[data-theme="dark"]`, `@media (prefers-color-scheme: dark)`)은 네 파일이 동일하다.
3. **GA4 (`G-RVTSQVCP76`)** — 각 페이지 `<head>` 에 **정확히 1회만**:
   - `<script async src="https://www.googletagmanager.com/gtag/js?id=G-RVTSQVCP76"></script>` 1개
   - `gtag('js', new Date()); gtag('config', 'G-RVTSQVCP76');` 1회
   - 페이지 안에 `gtag.js` 스크립트나 `gtag('config', ...)` 를 **추가로 넣지 않는다** (중복 실행 방지).
4. **게임 달력 ↔ 구동 진단 연결** — `index.html` 상세 모달의 `내 PC 구동 진단` 버튼(`./pc-check.html?game=<key>`)은 `pc-check.html` 에 등록된 게임과 **정확히 일치할 때만** 표시된다. 검증된 6종은 `index.html` 의 `PC_CHECK_GAMES`(pc-check.html `GAMES` 의 `id`·영문명 기준) 목록으로 맞추고, 수집기가 자동 등록한 신규 게임은 **Steam App ID 정확 일치**만 `web/diagnosis-link.js`(`data/game-index.json`)로 연결한다(제목 유사도 매칭 금지). 목록에 없는 게임에는 버튼을 넣지 않는다. `index.html` 의 `PC_CHECK_GAMES` 를 늘리면 `pc-check.html` 의 `GAMES` 도 함께 맞춘다.

## 자동 갱신 시 보존 규칙 (매일 10:00 할인 알림 작업이 반드시 지킬 것)

`game-deals-site/index.html` 을 오늘의 딜로 갱신할 때 아래를 **삭제·덮어쓰지 않는다**.

- [ ] 상단 공통 이동 메뉴 `<nav class="site-nav" aria-label="사이트 이동"> … </nav>` 와 `.site-nav` CSS 블록(4개 링크)
- [ ] 같은 폴더의 **`optimize.html`**·**`gpu.html`**·**`pc-check.html`** (삭제·덮어쓰기·이동 금지, 갱신 대상이 아님)
- [ ] GA4 `G-RVTSQVCP76` 스니펫 1회 (중복 금지)
- [ ] `gdc_theme` 테마 초기화 스크립트(`initTheme`, `#theme-toggle`)와 테마 CSS 변수
- [ ] 기존 기능: `DEALS` 배열 · `EVENTS` · `UPCOMING_SALES` · `deadlineSignature()` · 검색 · 필터 (`gdc_platform`, `gdc_filter`, `gdc_price`, `gdc_genre`) · `saved:<id>` · `claimed:<id>` · 가격 이력 · 상세 모달 · `pc-check.html` 연결(`PC_CHECK_GAMES`, `pcCheckKey`, `.pc-check-link`, `attachDiagnosisLink`) · `index.html`의 `<script src="./web/diagnosis-link.js">` · `index.html` 의 `<!-- 보존 규칙(자동 갱신 필수) -->` 주석
- [ ] `data/` (게임 요구 사양 DB) · `scripts/` · `web/` · `tests/`
- [ ] `pc-check.html`의 `<script src="./web/diagnosis-loader.js" defer></script>` · `<script src="./web/partial-diagnosis.js" defer></script>` 두 줄(기존 6종 `GAMES`·`CPU`·`GPU` 배열은 그대로)
- [ ] `.nojekyll`
- [ ] 할인 갱신 커밋 **전에** 수집기 실행: `python3 scripts/collect_games.py --root . --live --max-new 10 --apply` (신규 Steam 게임만 최대 10개, 이미 등록·예외인 게임은 재조회하지 않음; 요청 사이 2초, 실패 시 `data/` 파일을 바꾸지 않고 종료 코드 2). `data/*.json`은 **같은 커밋**에 포함
- [ ] 커밋·푸시: `git add index.html optimize.html gpu.html pc-check.html data scripts web tests .gitignore && git commit -m "Update game deals YYYY-MM-DD" && git push origin main` 후 네 URL 모두 HTTP 200 확인
  - https://promptdeskkr-cmd.github.io/game-deals/
  - https://promptdeskkr-cmd.github.io/game-deals/optimize.html
  - https://promptdeskkr-cmd.github.io/game-deals/gpu.html
  - https://promptdeskkr-cmd.github.io/game-deals/pc-check.html

## 게임 사양 자동 수집기 (v1 · 2026-12-26)

- **대상**: 달력 `index.html`의 `DEALS`에 있는 **Steam 게임 중 아직 `data/games.json`에 없고 `data/needs_review.json`에 없는 신규 App ID만**. 에픽·GOG·스토브 등 비Steam 딜과 애매한 사양은 자동 등록하지 않고 `needs_review.json`에 사유만 기록한다. 유료 API 없음(Steam Store `appdetails` 엔드포인트만 사용).
- **기존 6종 보존**: `data/games.json`의 첫 6개(호그와트 레거시·와일드 하츠·메트로 엑소더스·엘든 링·발더스 게이트 3·사이버펑크 2077)와 `data/hardware.json`의 CPU 23·GPU 35는 `pc-check.html`에서 추출한 검증 데이터다. **삭제·수정 금지**. 신규 게임은 `id: steam-<appid>`로 뒤에 덧붙는다.
- **실행**: `python3 scripts/collect_games.py --root . [--live --max-new 10] [--apply]` — 기본은 dry-run(저장 없음). `--apply` 는 검증 통과한 `data/games.json`·`data/needs_review.json`·`data/game-index.json` 세 파일만 원자적으로 쓴다. 네트워크 오류·429/403이 나면 `data/` 를 바꾸지 않고 종료 코드 2로 멈춘다(우회·재시도 없음).
- **로딩**: `pc-check.html`은 페이지 내 기존 6종과 `CPU`·`GPU`를 그대로 두고, `web/diagnosis-loader.js`가 `data/games.json`의 스키마 검증을 통과한 신규 게임(`review_state: auto_parsed`, 전체 판정)만 추가한다. JSON이 없거나 실패하면 기존 6종만 표시된다.
- **테스트**: `python3 -m unittest discover -s tests -v` (30건) · `node tests/test_web.cjs` (8 assertions) · `node tests/test_partial_web.cjs` (13 assertions).

## 게임 사양 자동 수집기 v1.1 — 부분 진단 (2026-12-26)

- **구분**: `data/games.json`(전체 판정, `review_state: auto_parsed`)과 **`data/requirements-catalog.json`(부분 진단, `status: partial`)** 을 분리한다. 부분 진단은 Steam 공식 표에서 확인한 수치(RAM·저장 공간 등)만 항목별로 비교하고, **전체 구동 판정·FPS·동급 성능은 제공하지 않는다**. `needs_review.json`의 해당 항목은 `state: partial`로 남아 전체 판정용 수동 확인 대상이다.
- **표시**: `web/partial-diagnosis.js`가 `pc-check.html`의 기존 상세 영역 아래에 **추가 게임 · 부분 진단** 섹션을 추가한다(검색·선택·최소/권장 요구 사항·`부분 진단 · 전체 구동 판정 보류` 경고). 달력 모달의 `pc-check.html?game=steam-<appid>` 딥링크는 해당 부분 진단 항목을 선택·이동한다. `requirements-catalog.json` 로딩 실패 시 기존 6종만 표시된다.
- **실행**: 이미 메모리에 캐시된 appdetails 응답은 `python3 scripts/reprocess_cache.py --root . --raw-dir <캐시폴더> --source-time <수집시각> --output <새 임시 폴더>`로 네트워크 없이 재처리하고, 결과 4개 파일(`games.json`·`needs_review.json`·`requirements-catalog.json`·`game-index.json`)만 검토 후 반영한다. 신규 App ID는 기존부터 `collect_games.py`가 전체 판정 → 부분 진단 → 수동 예외 순으로 처리한다(부분 진단 성공 시 `needs_review`에 `state: partial`로 기록, 재실행 시 재조회 없음).
- **현재 상태(2026-12-26)**: 전체 판정 6종 + 부분 진단 28종(총 연결 34종), `needs_review` 56건(부분 28 + 비Steam 28). `data/hardware.json` 변경 없음.

유실됐다면 위 "공유하는 것"의 마크업·규칙대로 복원한다. 스케줄·프론트매터(`meta.json`, `action.md` frontmatter)는 이 문서와 무관하게 변경하지 않는다.
