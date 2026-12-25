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
4. **게임 달력 ↔ 구동 진단 연결** — `index.html` 상세 모달의 `내 PC 구동 진단` 버튼(`./pc-check.html?game=<key>`)은 `pc-check.html` 에 등록된 게임과 **정확히 일치할 때만** 표시된다. 매칭은 `index.html` 의 `PC_CHECK_GAMES`(pc-check.html `GAMES` 의 `id`·영문명 기준) 목록으로만 하며, 목록에 없는 게임에는 버튼을 넣지 않는다. `pc-check.html` 의 `GAMES` 를 늘리면 `PC_CHECK_GAMES` 도 함께 맞춘다.

## 자동 갱신 시 보존 규칙 (매일 10:00 할인 알림 작업이 반드시 지킬 것)

`game-deals-site/index.html` 을 오늘의 딜로 갱신할 때 아래를 **삭제·덮어쓰지 않는다**.

- [ ] 상단 공통 이동 메뉴 `<nav class="site-nav" aria-label="사이트 이동"> … </nav>` 와 `.site-nav` CSS 블록(4개 링크)
- [ ] 같은 폴더의 **`optimize.html`**·**`gpu.html`**·**`pc-check.html`** (삭제·덮어쓰기·이동 금지, 갱신 대상이 아님)
- [ ] GA4 `G-RVTSQVCP76` 스니펫 1회 (중복 금지)
- [ ] `gdc_theme` 테마 초기화 스크립트(`initTheme`, `#theme-toggle`)와 테마 CSS 변수
- [ ] 기존 기능: `DEALS` 배열 · `EVENTS` · `UPCOMING_SALES` · `deadlineSignature()` · 검색 · 필터 (`gdc_platform`, `gdc_filter`, `gdc_price`, `gdc_genre`) · `saved:<id>` · `claimed:<id>` · 가격 이력 · 상세 모달 · `pc-check.html` 연결(`PC_CHECK_GAMES`, `pcCheckKey`, `.pc-check-link`) · `index.html` 의 `<!-- 보존 규칙(자동 갱신 필수) -->` 주석
- [ ] `.nojekyll`
- [ ] 커밋·푸시: `git add index.html optimize.html gpu.html pc-check.html && git commit -m "Update game deals YYYY-MM-DD" && git push origin main` 후 네 URL 모두 HTTP 200 확인
  - https://promptdeskkr-cmd.github.io/game-deals/
  - https://promptdeskkr-cmd.github.io/game-deals/optimize.html
  - https://promptdeskkr-cmd.github.io/game-deals/gpu.html
  - https://promptdeskkr-cmd.github.io/game-deals/pc-check.html

유실됐다면 위 "공유하는 것"의 마크업·규칙대로 복원한다. 스케줄·프론트매터(`meta.json`, `action.md` frontmatter)는 이 문서와 무관하게 변경하지 않는다.
