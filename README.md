# 범어자이 (Beomeo Xi) 홍보 페이지

대구 수성구 범어동 **범어자이**(동대구로80길 40)를 소개하는 정적 홍보 페이지입니다.
빌드 도구 없이 HTML·CSS·JS와 JSON 데이터만으로 동작하며, Vercel에서 정적 사이트로 배포합니다.

- 운영 사이트 <https://beomeoxi.vercel.app/>
- 문의 전화·상담 신청 폼은 의도적으로 넣지 않았습니다.

## 폴더 구조

```
beomeoxi/
├─ index.html            페이지 본문(모든 섹션의 마크업)
├─ archive.html          공식 홈페이지(xi.co.kr/dgb · m.xi.co.kr) 전수 아카이브 뷰
├─ robots.txt            검색로봇 안내 (전체 허용 + sitemap 위치)
├─ sitemap.xml           검색엔진 제출용 URL 목록 (자동 생성, 직접 수정 금지)
├─ css/style.css         디자인 토큰과 전체 스타일
├─ js/app.js             내비게이션, 카운트업, 기사 모달, 갤러리/평면도 탭, 라이트박스
├─ js/archive.js         아카이브 렌더러 (목차·탭·라이트박스·영상 파사드)
├─ scripts/build_articles.py  기사별 공유 페이지(articles/{id}/index.html) 생성기
├─ articles/{id}/        기사 하나만 가리키는 공유 URL + OG 미리보기 (자동 생성, 직접 수정 금지)
├─ data/
│  ├─ articles.json      주간 기사 (여기에만 추가하면 목록·발행일이 자동 갱신)
│  ├─ gallery.json       뷰 갤러리 사진과 분류(filters)
│  ├─ floorplans.json    평면 타입·면적·특징
│  └─ archive.json       공식 홈페이지에서 수집한 메뉴·텍스트·표·영상 메타
└─ assets/
   ├─ photos/            최적화된 사진 (파일명은 영문 슬러그)
   ├─ floorplans/        GS건설 공식 평면도 8장
   ├─ archive/           공식 홈페이지 원본 이미지 (dgb 30개 페이지 + 월별 공사사진)
   ├─ og-image.png       SNS 공유 카드 1200×630
   └─ favicon.svg
```

## 공식 홈페이지 아카이브 (`archive.html`)

GS건설 자이 공식 분양 홈페이지(**https://xi.co.kr/dgb**)와 자이 단지정보(**https://m.xi.co.kr/AptComplex/apt_view?aptSeq=467**)의
모든 메뉴를 통째로 보존한 기록입니다. 원문이 닫혀도 남도록 이미지는 전부 내려받아 `assets/archive/` 에 두었고,
외부 핫링크는 없습니다.

- 수집 대상 — 사업안내 5개(사업개요·입지환경·프리미엄·브랜드소개·오시는길), 단지안내 8개, 세대안내 6개(E-모델하우스 포함),
  분양안내 7개(명의변경·84㎡A~E·114㎡ 옵션안내문), 홍보센터 3개(홍보영상·자이TV·언론보도 24건), 공사정보(2022.12~2025.10 월별 공정률 + 현장사진 70장),
  자이 단지정보(평형정보 8타입·특장점)까지 **30개 페이지 · 이미지 109장 · 영상 30편**.
- `data/archive.json` 이 단일 소스입니다. 블록 타입은 `img`(poster=세로로 긴 안내문) / `tabs` / `table` / `text` / `note` / `video` / `links` / `emodel` 입니다.
- 원문이 4,000px인 월별 공사현장 사진은 보기 좋게 2,600px로 줄였고, 모바일용 축소본(동일 도안)은 중복이라 받지 않았습니다.
- E-모델하우스는 3D 파노라마 투어(TDV)로만 동작해 이미지로 담을 수 없어, 투어로 가는 링크와 안내만 남겼습니다.
- 다시 수집하려면 저장소 밖의 크롤러(`beomeo-zai/tools/crawl_archive.py`)를 돌린 뒤 `site/` 를 커밋하면 됩니다.

## 매주 기사 추가하기

`data/articles.json`의 `articles` 배열 **맨 앞**에 객체 하나를 추가하면 됩니다.
페이지의 기사 카드, 발행일, 기사 수가 자동으로 다시 계산됩니다.
**기사에는 사진(`image` · `imageCaption`)이 함께 올라갑니다** — 카드와 기사 전문 모두에 표시됩니다.

```json
{
  "id": "2026-11-30-weekly",
  "date": "2026-11-30",
  "category": "상가 · 생활",
  "title": "기사 제목",
  "excerpt": "목록 카드에 보일 두 줄 요약.",
  "image": "assets/photos/27-live-gate2.jpg",
  "imageCaption": "사진 설명과 촬영일 — 직접 촬영 (2026-11-06)",
  "imageAlt": "화면 낭독기용 사진 설명 (선택)",
  "imagePosition": "50% 45%",
  "body": [
    { "type": "lead",  "text": "리드 문장(굵게 표시)" },
    { "type": "p",     "text": "본문 문단" },
    { "type": "h",     "text": "소제목" },
    { "type": "quote", "text": "가운데 정렬 인용문" }
  ],
  "sources": ["근거 자료 1", "근거 자료 2"],
  "source": "범어자이 홍보자료"
}
```

- **기사에는 사진이 반드시 붙습니다.** `image`(경로)와 `imageCaption`(캡션)은 필수 항목이고, 기사 카드(1면·2면)와 기사 전문(모달) 양쪽에 표시됩니다. 카드 사진을 누르면 기사가 열리고, 전문 사진을 누르면 원본 크기로 크게 볼 수 있습니다.
- `image`가 빠진 기사는 기본 사진(`assets/photos/01-hero.jpg` · GS건설 공식 조감도)이 대신 나오므로 목록이 깨지지 않습니다. 새 기사에도 가능하면 그 기사에 맞는 사진을 꼭 넣어 주세요.
- `imageAlt`는 화면 낭독기용 설명(선택, 없으면 `imageCaption`을 씁니다). `imagePosition`은 세로 사진을 가로 틀에 담을 때 남길 위치를 정하는 값입니다(선택, 기본 `50% 50%`, 예: 인물·간판이 위쪽이면 `50% 30%`).
- `body` 블록 타입은 `lead` / `p` / `h` / `quote` 네 가지입니다.
- `sources`는 기사 끝 "근거 자료" 목록으로 출력됩니다. **확인된 사실과 추정을 섞지 말고, 추정은 문장에서 완화해 쓰세요.**
- JSON 문법(쉼표, 따옴표)만 지키면 됩니다. 오류가 있으면 페이지에 안내 문구가 뜨고 나머지 섹션은 정상 동작합니다.
- **기사를 추가했으면 공유 페이지도 다시 만드세요.** 저장소 루트에서 `python3 scripts/build_articles.py`를 실행하면 `articles/{id}/index.html`이 기사마다 새로 생성되고, 목록에서 빠진 기사의 옛 페이지는 지워집니다. 같은 실행에서 메인·아카이브·기사 전체를 담은 `sitemap.xml`도 다시 써집니다. 생성된 파일도 함께 커밋해야 합니다.

## 기사별 공유 URL (`articles/{id}/`)

기사 하나를 카카오톡·SNS로 보낼 때는 메인 주소 대신 그 기사의 공유 주소를 씁니다.

- Vercel — `https://beomeoxi.vercel.app/articles/{id}/`
- 주소창 복사본 — `https://beomeoxi.vercel.app/?article={id}` (기사 모달을 열면 주소창이 이 꼴이 됩니다)

이 주소는 그 기사의 `<title>`·`og:title`·`og:description`·`og:image`(기사 사진 절대 URL)·`twitter:*`를 가진 정적 HTML이라, 링크를 붙여 넣으면 **그 기사의 제목·요약·사진이 미리보기로 뜹니다.** 사람이 열면 곧바로 `../../#article={id}`로 넘어가 메인 페이지의 해당 기사 모달이 바로 열립니다(자바스크립트가 없으면 `<meta http-equiv="refresh">` 폴백).

`?article={id}` 주소는 루트 `index.html`이 아니라 그 기사 페이지로 응답해야 카카오톡 등에서도 기사 OG가 잡힙니다. 그 역할은 루트 `vercel.json`이 합니다.

```json
{
  "routes": [
    { "src": "^/$", "has": [{ "type": "query", "key": "article", "value": "(?<id>[A-Za-z0-9._-]+)" }],
      "dest": "/articles/$id/index.html" },
    { "handle": "filesystem" }
  ]
}
```

`rewrites`(`source`/`destination`)로는 동작하지 않았습니다 — `/`가 실제 파일 `index.html`이라 Vercel이 rewrite보다 filesystem을 먼저 봅니다. 그래서 filesystem 처리 앞에 규칙을 두는 `routes`로 같은 일을 합니다(stage에서 확인).

그래서 기사 페이지가 사람을 다시 `?article={id}`로 넘기면 무한 리다이렉트가 됩니다. `articles/{id}/index.html`의 이동 경로(meta refresh·`location.replace`·CTA 버튼)는 반드시 `#article={id}` 해시이며, `build_articles.py`가 그렇게 생성합니다. 로컬에서 rewrite까지 흉내 내 검증할 때는 `python3 scripts/local_server.py`를 씁니다.

메인 페이지에서는 기사를 열면 주소창이 `?article={id}`로 바뀌고, 닫으면 원래 주소로 돌아옵니다. 기사 모달 하단의 **「공유 링크 복사」** 를 누르면 지금 보고 있는 도메인 기준 공유 주소가 클립보드에 복사되고(`navigator.share`가 있는 모바일에서는 「공유하기」 버튼도 함께 나옵니다) "링크가 복사되었습니다" 안내가 뜹니다. `#article={id}` 해시로 들어와도 같은 기사가 열립니다.

## 사진 추가하기

### 뷰 갤러리 (`data/gallery.json`)

```json
{
  "id": "city-3",
  "src": "assets/photos/12-resident-cityview.jpg",
  "alt": "화면 낭독기용 설명",
  "label": "사진 제목",
  "desc": "한두 줄 설명 (선택)",
  "tag": "city",                         // filters의 key 중 하나
  "credit": "호갱노노 입주민 게시",       // 출처 표기 (필수)
  "creditUrl": "https://hogangnono.com/community/apts/apts-7409999",
  "date": "2026-01-12",
  "source_note": "원문 설명 (선택)"
}
```

- `credit`은 필수입니다. `creditUrl`이 있으면 캡션과 크게 보기 화면에서 "원문 보기" 링크가 되고, 없으면(직접 촬영 등) 출처 표기만 글자로 나옵니다. **출처 없는 사진은 올리지 마세요.**
- 사진 하나가 여러 분류에 들어가야 하면 `"tags": ["live", "night"]`처럼 배열로 적습니다(`tag` 하나만 쓸 수도 있습니다).
- 분류를 새로 만들려면 `filters` 배열에 `{ "key": "…", "label": "…" }`를 추가합니다.
- 사진은 긴 변 1300px 이내, JPEG 품질 82 정도로 줄여 `assets/photos/`에 넣는 것을 권장합니다(원본은 `../../assets/`에 보관).

### 직접 촬영한 세대 실사 사진

고층·저층·시티뷰 등 직접 찍은 사진은 `assets/photos/`에 넣고 `gallery.json` 항목을 추가하면
지금의 입주민 게시 사진과 같은 자리에 바로 표시됩니다. `credit`은 `"직접 촬영"`, `creditUrl`은 비워 둡니다.

현재 등록된 직접 촬영 실사 13장(`현장 실사` 탭):

| 파일 | 내용 | 촬영일 |
|---|---|---|
| `52-live-winter-beomeo.jpg` | 나뭇가지 사이로 내려온 겨울 볕을 받아 크림빛으로 물든 단지 전경 (입주민 직접 촬영) | 2026-12-14 |
| `53-yasigol-winter-steps.jpg` | 야시골공원 안내판 옆 나무 계단, 가지 사이로 쏟아지는 겨울 볕 (입주민 직접 촬영) | 2026-12-14 |
| `46-live-xi-santa-hat.jpg` | 엘리베이터 문이 열리면 마주하는 석재 벽면의 후광 조명 켜진 XI 사인과 이름 끝에 얹힌 빨간 산타 모자 (입주민 직접 촬영) | 2026-12-04 |
| `44-live-xi-sign-winter.jpg` | 주출입구 문주 — 짙은 차콜 세로 루버 벽과 하얀 Xi 범어자이 사인, 겨울 나뭇가지 (입주민 직접 촬영) | 2026-12-01 |
| `45-live-courtyard-pine-sculpture.jpg` | 101동 앞 마당 — 소나무 두 그루와 주황·파랑·초록 야외 조형물 (입주민 직접 촬영) | 2026-12-01 |
| `43-live-west-83tower-sunset.jpg` | 서향 세대 창밖 — 황금빛 노을과 83타워·산 능선·도심 스카이라인 | 2026-11-29 |
| `41-live-south-high-view.jpg` | 남향 고층 세대 창밖 — 야시골 숲·수성구 도심·노을 받은 산 능선 | 2026-11-28 |
| `42-live-dongdaeguro-towers.jpg` | 동대구로 가로수 너머로 올려다본 두 동과 XI 로고 | 2026-11-28 |
| `27-live-gate2.jpg` | GATE 2 정문과 범어자이 사인, 뒤로 선 세 동 | 2026-11-06 |
| `28-live-towers.jpg` | 주택가 골목에서 올려다본 단지 | 2026-11-15 |
| `29-live-night.gif` | 야간 경관조명 라인과 XI 사인 (움직이는 GIF, 원본 유지) | 2026-11-21 |
| `36-live-entrance-night.jpg` | 주출입구의 밤 (입주민 직접 촬영) | 2026-11-24 |
| `37-live-courtyard-pine-night.jpg` | 안쪽 마당의 소나무 (입주민 직접 촬영) | 2026-11-24 |

세로 사진은 긴 변 1300px·JPEG 품질 82로 줄였고, GIF는 애니메이션을 살리려고 원본을 그대로 두었습니다(2.5MB, 갤러리에서 지연 로딩).

### 외부에서 가져온 실사 6장 (2026-11-23 추가)

네이버 블로그와 호갱노노에서 **워터마크·텍스트 배너가 없는 사진만** 골라 등록했습니다.
원문 링크는 `creditUrl`에, 원본 파일은 `../../assets/photos/`에 보관합니다.

| 파일 | 내용 | 분류 | 출처 |
|---|---|---|---|
| `30-beomeo-day.jpg` | 102동과 '범어자이 Square' 상가동, 맑은 낮 | 현장 실사 | 네이버 블로그 '어나드범어' (<https://blog.naver.com/anadd_/224192118336>, 2026-02-23 게시) |
| `31-beomeo-sign-night.jpg` | 밤에 켜진 '범어자이' 사인과 가로 조명 | 현장 실사 · 야경 | 네이버 블로그 '범어에 살으리랏다' (<https://blog.naver.com/beomou/224138489055>, 2025-12-31 촬영) |
| `32-elysian-garden.jpg` | 조경 공간 'Elysian Garden' 석재 사인 (밤) | 조경 · 야경 | 위와 같은 게시글 |
| `33-landscape-night.jpg` | 푸른 조명이 비치는 조경 수벽과 징검다리 | 조경 · 야경 | 위와 같은 게시글 |
| `34-yasigol-view.jpg` | 고층에서 내려다본 범어동 주택가와 야시골 숲 | 숲 | 네이버 블로그 '어나드범어' (<https://blog.naver.com/anadd_/224293088344>, 2026-04-19 촬영) |
| `35-beomeo-night.jpg` | 세 동과 104동의 야경 전경 | 야경 · 현장 실사 | 네이버 블로그 '범어에 살으리랏다' (위와 같은 게시글) |

- 원본은 900~966px 폭이라 늘리지 않고 그대로 두었습니다(EXIF는 저장하며 제거).
- 호갱노노 '서향 뷰·이월드 불꽃놀이' 사진은 **이미 야경 섹션의 `18-resident-night.jpg`로 쓰고 있어** 갤러리에 중복 등록하지 않았습니다.
- 같은 게시글에는 부동산·청소업체 워터마크가 박힌 사진과 공사 중 사진이 섞여 있어, 사진마다 원본 크기로 확인한 뒤 골랐습니다.

### 야시골공원 사진

`index.html`의 `.park__grid` 안에 `<li>` 하나를 추가하고, `data-zoom`(원본 경로)·`data-cap`(출처 포함 캡션)을
다른 항목과 같은 형식으로 맞춰 주세요. 라이트박스 이전/다음 이동은 `data-group="park"`으로 묶입니다.

## 섹션 접기 · 재방문 안내

- `단지개요(#overview)`·`평면도(#plan)`·`입지·FAQ(#location)` 헤더 오른쪽의 **접기/펼치기** 알약 버튼으로 각 섹션을 접습니다. 주간소식(`#news`)과 뷰(`#view`)는 항상 펼침입니다.
- 페이지 맨 아래(푸터 마지막)의 **재방문 시 기본 정보를 닫아드릴까요?** 패널에 `기본 정보 닫기 / 기본 정보 보기` 버튼이 있습니다. 이 버튼은 세 섹션을 한 번에 접거나 펴고, 선택을 `localStorage`의 `beomeo_fold_pref`(`open`·`closed`)에 저장해 다음 방문에도 유지합니다.
- 방문 횟수는 `beomeo_visit_count`로 셉니다. `beomeo_last_visit` 기준 30분 안의 새로고침은 같은 방문으로 보고, **3번째 방문부터는 기본 정보가 자동으로 접힌 채 열립니다**(명시적으로 고른 `beomeo_fold_pref`가 있으면 그 선택이 우선).
- 개별 섹션의 접힘 상태는 `localStorage`의 `beomeo_collapsed_sections`(배열, 예: `["overview","plan"]`)에 저장되어 새 방문·새로고침에도 유지됩니다. 저장값이 깨져 있으면 무시하고 모두 펼친 상태로 시작합니다.
- 접힌 섹션의 내용은 `inert` 처리되어 키보드·스크린리더가 건너뜁니다. 상단 메뉴·앵커로 접힌 섹션(또는 그 안쪽 `#school`·`#faq`)을 찾아가면 자동으로 펼친 뒤 부드럽게 이동합니다.
- `<button class="sec-fold" data-fold="섹션id" aria-controls="섹션id-body">`를 추가하고 본문을 `<div class="sec-body" id="섹션id-body"><div class="sec-body__inner">…</div></div>`로 감싸면 같은 방식으로 동작합니다.

## 하단 푸터 액션

- **맨 위로** — 히어로까지 부드럽게 스크롤합니다(`#to-top`).
- **즐겨찾기 추가** — 북마크 단축키(`Ctrl/Command + D`)와 모바일 '홈 화면에 추가' 방법을 안내하는 모달(`#fav-modal`)을 엽니다. Web Share API가 있으면 '공유하기'가 함께 나오고, '링크 복사'는 클립보드가 막히면 `execCommand`로 대체합니다.

## 범어초 통학 안내

`#location`의 입지 표 아래 `.school` 블록이 도보 실측(정문 1.0km·19분, 쪽문 진입 15~17분대)과 통학버스(등교·하교 각 4회 순환, 차량·시니어 안전도우미, 최대 7년 지원)를 함께 보여 줍니다. 같은 내용이 FAQ 두 항목(배정 학교 / 통학버스와 안전 지원)에도 들어 있습니다. 수치를 바꿀 때 세 곳을 함께 맞춰 주세요.

## 평면도 바꾸기

`data/floorplans.json`의 `types` 배열을 수정합니다. `img` 경로만 바꿔도 탭·표·확대 모달이 함께 갱신됩니다.
새 타입을 넣으면 탭과 "타입 한눈에 보기" 표에도 자동으로 추가됩니다(표에는 아파트 타입만 표시).

## 로컬에서 확인하기

JSON을 `fetch`로 읽으므로 파일을 더블클릭하지 말고 간단한 서버로 열어 주세요.

```bash
cd beomeoxi
python3 -m http.server 8123
# http://127.0.0.1:8123/
```

## 자료 출처

- 단지 개요·조감도·배치도·동호수배치도·커뮤니티센터·단지설계·평면도: GS건설 자이(<https://xi.co.kr/dgb>) 공식 자료 — 주간 조감도는 Xi 공홈 사업개요·단지정보 이미지, 사업 개요 항공 조감도는 Xi 공홈 단지설계 이미지에서 추출
- 뷰 실사: 호갱노노 '입주민 이야기' 게시글(원문 링크 표기), 네이버 블로그 '범어에 살으리랏다'·'어나드범어'(원문 링크 표기)
- 야시골공원 사진: <https://cklee88.tistory.com/537>
- 야간 조감도: 대경일보 게재
- 거리·시간: 카카오맵 경로 실측(2026-11-23 조회) — 범어초 통학버스 최대 7년 지원은 헤럴드경제 2026-02-19 보도, 운행 횟수·도우미 운영은 입주민 후기·공개 단지 안내

이미지는 소비자의 이해를 돕기 위한 것으로 실제와 다를 수 있으며, 기재 수치는 2026년 11월 24일 기준입니다.
