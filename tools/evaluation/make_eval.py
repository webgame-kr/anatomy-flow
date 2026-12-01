"""평가 자료 생성기 (STEP 07-B, 개발 도구).

python tools/evaluation/make_eval.py          evaluation/manifest.json · llms.txt · docs/evaluation/GPT_EVALUATION_GUIDE.md · evaluate.html
python tools/evaluation/make_eval.py --pack   위 + 올리기용 ZIP (tools/out/gpt-eval/, Git 제외)

GPT에 줄 자료에는 교재·강의·전사본·용어 후보(비공개)를 넣지 않는다.
"""
import html
import json
import os
import subprocess
import sys
import zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SITE = 'https://webgame-kr.github.io/anatomy-flow/'


def rd(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f:
        return f.read()


def w(p, t):
    p = os.path.join(ROOT, p)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        f.write(t)


AREAS = [
    ('anatomy', '해부학 모형', '실제 전신·장기 모형을 쓰는가. 위치 관계가 맞는가. 개념 모형을 실제처럼 보이지 않는가'),
    ('immersion', '전신 기반 연출', '전신 → 장기 강조 → 주변 투명 → 확대 → 반응 → 전신 복귀가 자연스러운가'),
    ('camera', '카메라', '갑작스러운 방향 전환, 가림, 너무 긴 이동이 없는가. 직접 돌리면 자동 추적이 쉬는가'),
    ('typing', '타이핑', '입력 → 판정 → 이동 → 다음 문제가 끊기지 않는가. 오답 뒤 바로 다시 쓸 수 있는가'),
    ('learning', '학습 설계', '세 모드의 문제·정보량이 실제로 다른가. 해설이 원인과 결과를 설명하는가'),
    ('leak', '정답 노출', '암기·추론 모드에서 제목·이름표·경로·미니맵·접근성 글자에 정답이 없는가'),
    ('terms', '한글 용어', '확정 이름과 검토 대기(†)를 구분하는가. 검색에서 한글·영어·라틴어가 되는가'),
    ('visual', '디자인', '정보 위계, 여백, 글자, 색이 한 앱처럼 일관되는가. 장식이 학습을 방해하지 않는가'),
    ('nav', '탐색', '홈·탐색·상세·학습·결과·오답이 이어지고 돌아올 자리를 잃지 않는가'),
    ('responsive', '반응형', '390·768·1280·1440·1920에서 겹침·넘침이 없는가'),
    ('a11y', '접근성', '키보드만으로 되는가. 초점이 보이는가. 이름·대비·움직임 줄이기'),
    ('error', '오류·빈 상태', '모형 실패·WebGL 없음·검색 없음에서 이유와 다음 행동을 알려 주는가'),
    ('honesty', '정직성', '가짜 기록·점수가 없는가. 교육용 근사·전문가 검토 전을 알리는가'),
]
S = lambda sid, name, url, steps, expect: {'id': sid, 'name': name, 'url': url, 'steps': steps, 'expect': expect}
SCEN = [
    S('A', '학습 시작', 'index.html?eval=1&reset=1#/home', ['홈에서 과목 하나를 고른다', '콘텐츠를 열고 모드·화면을 고른다', '학습 시작'], ['선택 상자를 다시 거치지 않고 바로 시작', '왼쪽 위 화살표로 상세로 나감', '목록으로 돌아오면 고른 과목이 남음']),
    S('B', '해부학 탐색', 'explorer.html?eval=1&panel=1', ['콩팥을 검색해 고른다', '확대와 주변 투명을 본다', '정보 칸의 하위 구조·미세 구조를 연다', '← 이전 위치'], ['실제 콩팥 모형 선택', '주변 구조가 투명해짐', '처음 카메라로 복귀', '오른쪽 클릭 메뉴']),
    S('C', '몰입형 기전', 'play.html?eval=1&lesson=cv.raas&mode=guide&pace=full&autostart=1', ['시작 카메라를 본다', '정답을 입력한다', '오답을 입력한다'], ['전신에서 콩팥의 실제 위치로 이동', '구·원통으로 만든 장기가 없음', '오답 글자가 사라지지 않음']),
    S('D', '혈액순환', 'play.html?eval=1&lesson=cv.blood_circulation&mode=guide&pace=full&autostart=1', ['끝까지 진행한다(콘솔에서 await nfEval.finish())'], ['심장·폐·온몸으로 물질이 이동', '모세혈관은 개념 장면이라고 표시', '끝나면 전신']),
    S('E', '복습', 'play.html?eval=1&reset=1&lesson=mx.lymph&mode=guide&pace=simple&autostart=1', ['한 번 틀리고 끝까지 푼다', '오답만 다시 풀기', '오답 노트'], ['결과 숫자가 실제 풀이와 같음', '맞힌 문제는 오답 노트에서 빠짐']),
    S('F', '휴대전화', 'index.html?eval=1#/library', ['화면 폭을 390으로 줄인다', '콘텐츠를 열어 학습을 끝낸다'], ['아래 메뉴', '위 HUD가 겹치지 않음', '입력판이 키보드에 가리지 않음(실기기에서만 확인 가능)']),
    S('G', '설정', 'index.html?eval=1&reset=1#/settings', ['어둡게·품질·움직임 줄이기를 바꾼다', 'Atlas와 학습 화면을 연다'], ['값이 유지됨']),
    S('H', '정답 노출', 'play.html?eval=1&lesson=cv.raas&mode=memory&pace=simple&autostart=1', ['문제마다 화면 글자를 살핀다(콘솔에서 nfEval.leaks())'], ['빈 목록']),
    S('I', '오류: 3D 없음', 'play.html?eval=1&nowebgl=1&lesson=cv.raas', ['화면을 본다'], ['이유와 다시 하는 방법', '가짜 모형으로 대체하지 않음']),
    S('J', '오류: 모형 내려받기 실패', 'explorer.html?eval=1&fail=models', ['화면을 본다'], ['불러오지 못한 수와 다시 시도']),
]
PARAMS = [('eval=1', '평가 모드. 기록이 실제 학습과 분리되고 오른쪽 위에 상태 상자와 window.nfEval이 생긴다. 이 탭에서 이어지며 eval=0으로 끈다'), ('panel=1', '상태 상자를 펼친 채'), ('reset=1', '평가 기록 비우기'), ('answers=1', '상태에 정답 포함(노출 검사를 할 때는 쓰지 않는다)'), ('quality=low', '3D 품질 낮음(느린 환경)'), ('nowebgl=1', 'WebGL이 없는 환경 흉내'), ('fail=models|parse|context|python|content', '모형 다운로드 실패 · 모형 해석 실패 · 그래픽 연결 끊김(restore=ms면 복구) · Python 실행 환경 · 콘텐츠 파일 실패 흉내'), ('slow=밀리초', '모형 응답을 늦춘다(실패와 따로 본다)'), ('mode=guide|memory|reasoning', '학습 모드'), ('pace=full|simple|free', '화면 방식'), ('autostart=1', '바로 시작'), ('finish=1', '정답으로 끝까지 자동 진행(결과 화면 확인용)')]
API = [('await nfEval.start(mode, pace)', '학습 시작'), ('nfEval.state()', '지금 상태(JSON): 문제·진행률·위치·카메라·오류'), ('await nfEval.answer("글자")', '실제 입력창으로 제출하고 결과를 기다림'), ('nfEval.answers()', '지금 문제의 허용 정답'), ('await nfEval.finish()', '남은 문제를 정답으로 끝까지'), ('nfEval.hint() / pause() / resume() / speed(1~6)', '힌트·일시정지·배속'), ('nfEval.leaks()', '화면에 정답이 있는지'), ('nfEval.find("콩팥") / await nfEval.open(id) / nfEval.back()', 'Atlas 찾기·이동·이전 위치'), ('nfEval.reset()', '평가 기록 비우기')]
KNOWN = ['의학 내용·3D 경로는 전문가 검토를 받지 않았다(EXPERT_REVIEWED 0).', '24개 가운데 5개만 처음부터 끝까지 실제 전신 모형이다. 나머지 19개는 전신에서 시작해 확대 개념 모형(절차 생성)으로 들어간다.', '판막·심근 움직임은 교육용 근사다. 혈압·호르몬은 방향과 단순 계산이며 임상 시뮬레이터가 아니다.', '한글 이름에 †가 있으면 검토 대기 후보다.', '실제 휴대전화, 실제 한글 입력기, 화면 읽기 프로그램은 시험하지 않았다.', 'RAAS 장면은 그리기 호출이 약 530회라 휴대전화에서 느릴 수 있다.']
SCALE = {'PASS': '직접 해 보고 기대대로 됨', 'PARTIAL': '일부만 됨 또는 불편', 'FAIL': '안 되거나 잘못됨', 'BLOCKED': '환경 때문에 시험할 수 없음', 'NOT TESTED': '해 보지 않음'}


def main():
    idx = json.loads(rd('content/lessons/index.json'))['lessons']
    cine = json.loads(rd('content/cinema/lessons.json'))['lessons']
    lessons = [{'id': x['id'], 'title': x['title'], 'system': x['system'], 'questions': x['questions'], 'scene': 'REAL_BODY' if cine.get(x['id'], {}).get('kind') in ('anatomy', 'body') else 'BODY_THEN_CONCEPT_MODEL', 'evidence_sourced': '{}/{}'.format(x['evidence']['sourced'], x['evidence']['total']) if x.get('evidence') else None, 'url': 'play.html?eval=1&lesson=' + x['id'] + '&mode=guide&pace=simple&autostart=1'} for x in idx if not x['id'].startswith('test.') and x.get('playable') is not False]
    man = {'name': 'NURSE FLOW 3D', 'version': 1, 'site': SITE, 'language': 'ko', 'note': '평가자는 직접 실행한 것만 PASS로 적는다. 코드나 스크린샷만 본 것은 NOT TESTED로 적고 따로 의견을 쓴다.', 'scale': SCALE, 'areas': [{'id': a, 'name': b, 'question': c, 'score': '0~5'} for a, b, c in AREAS], 'scenarios': SCEN, 'params': dict(PARAMS), 'api': dict(API), 'known_limitations': KNOWN, 'lessons': lessons, 'screens': [[1920, 1080], [1440, 900], [1280, 720], [768, 1024], [390, 844]],
           'result_template': {'evaluator': '', 'date': '', 'environment': {'browser': '', 'webgl': '', 'viewport': '', 'how': 'live | screenshots | code'}, 'scenarios': [{'id': 'A', 'result': 'PASS|PARTIAL|FAIL|BLOCKED|NOT TESTED', 'evidence': '본 것·상태 JSON', 'problem': ''}], 'areas': [{'id': 'anatomy', 'score': None, 'why': ''}], 'issues': [{'severity': 'critical|major|minor', 'where': 'URL·화면', 'steps': [], 'expected': '', 'actual': '', 'suggestion': ''}], 'medical_concerns': [{'where': '', 'statement': '', 'concern': '', 'source': '교재·지침을 적는다. 근거가 없으면 UNVERIFIED'}], 'top3': []}}
    w('evaluation/manifest.json', json.dumps(man, ensure_ascii=False, indent=1) + '\n')

    def table(rows, head):
        return '| ' + ' | '.join(head) + ' |\n|' + '---|' * len(head) + '\n' + '\n'.join('| ' + ' | '.join(str(c).replace('|', '\\|') for c in r) + ' |' for r in rows)
    guide = f'''# GPT 평가·시험 안내 (NURSE FLOW 3D)

생성: `tools/evaluation/make_eval.py`. 기계가 읽는 같은 내용: `evaluation/manifest.json`.

## GPT에게 줄 말 (그대로 붙여 넣기)

> 너는 간호학 학습 앱 NURSE FLOW 3D의 독립 평가자다. `manifest.json`의 시나리오 A~J를 하나씩 실행하고 `areas` 13개를 0~5로 채점하라.
> 브라우저를 쓸 수 있으면 {SITE}evaluate.html 에서 시작하고, 링크의 `?eval=1` 화면을 직접 조작하라. 브라우저가 없으면 함께 준 화면 그림·영상 장면·시험 결과만 보고, 직접 하지 않은 항목은 NOT TESTED로 적어라.
> 실행하지 않은 것을 PASS로 적지 마라. 의학 내용은 근거(교재·지침)를 밝히고 근거가 없으면 UNVERIFIED로 적어라. `known_limitations`에 있는 것은 새 결함으로 세지 말되 심각하면 이유를 적어라.
> 결과는 `result_template` 형식의 JSON 하나와, 가장 먼저 고칠 세 가지를 한국어로 써라.

## 세 가지 방법

1. **직접 조작(권장):** 브라우저를 쓰는 GPT(에이전트)에게 `{SITE}evaluate.html`을 준다. WebGL이 필요하다. 느리면 `&quality=low`를 붙인다.
2. **파일로:** `python tools/evaluation/make_eval.py --pack`이 만든 ZIP(안내·목록·화면 그림·플레이 장면·시험 결과·핵심 코드)을 올린다.
3. **로컬:** `python -m http.server 8771` 뒤 `http://localhost:8771/evaluate.html`. GPT는 localhost에 들어올 수 없으므로 사람이 결과를 옮긴다.

## 주소 값

{table(PARAMS, ['값', '뜻'])}

## 콘솔 API (`?eval=1`)

{table([('`' + a + '`', b) for a, b in API], ['부르기', '하는 일'])}

## 시나리오

{chr(10).join(f"### {s['id']}. {s['name']}{chr(10)}{chr(10)}`{s['url']}`{chr(10)}{chr(10)}" + chr(10).join(f'{i + 1}. {x}' for i, x in enumerate(s['steps'])) + chr(10) + chr(10) + '기대: ' + ' · '.join(s['expect']) + chr(10) for s in SCEN)}
## 채점

{table(AREAS, ['id', '영역', '묻는 것'])}

0 = 안 됨, 3 = 쓸 수 있음, 5 = 대표 작품 수준. 판정: {', '.join(f'{k}({v})' for k, v in SCALE.items())}

## 자동 시험

`evaluate.html`의 단추 또는 콘솔에서:

```js
(await import('./tests/app-scenarios.js')).run()   // 앱 화면
(await import('./tests/ux-scenarios.js')).run()    // 사용성 A~G
(await import('./tests/ux-scenarios.js')).leaks()  // 정답 노출(약 3분)
```

## 알고 있는 한계

{chr(10).join('- ' + k for k in KNOWN)}

## 비공개

교재·강의·녹음 전사본·미확정 용어 후보는 평가 자료에 넣지 않는다. 의학 근거의 쪽 번호만 공개한다(`docs/development/CARDIOVASCULAR_TEXTBOOK_MAPPING.csv` 등).
'''
    w('docs/evaluation/GPT_EVALUATION_GUIDE.md', guide)
    w('llms.txt', f'''# NURSE FLOW 3D

> 실시간 3D 인체 모형에서 기전을 타이핑으로 익히는 간호학 학습 웹앱(한국어, 정적 사이트, 로그인 없음).

## 평가자에게

- [평가 시작]({SITE}evaluate.html): 시나리오 링크와 자동 시험 단추
- [평가 안내]({SITE}docs/evaluation/GPT_EVALUATION_GUIDE.md): 방법·채점·콘솔 API
- [기계용 목록]({SITE}evaluation/manifest.json): 시나리오·채점·콘텐츠 {len(lessons)}개·결과 형식
- `?eval=1`을 붙이면 기록이 분리되고 `window.nfEval`로 상태를 읽고 조작할 수 있다. JavaScript와 WebGL이 필요하다.

## 화면

- [홈]({SITE}index.html) · [기전 학습]({SITE}index.html#/library) · [해부학 Atlas]({SITE}explorer.html)

## 문서

- [디자인 시스템]({SITE}docs/development/UNIFIED_DESIGN_SYSTEM.md) · [STEP 07-B 보고서]({SITE}docs/development/STEP_07B_REPORT.md) · [남은 한계]({SITE}docs/development/REMAINING_UI_LIMITATIONS.md)
''')
    e = html.escape
    rows = ''.join(f'''<section class="sc" id="s-{s['id']}"><h3>{s['id']}. {e(s['name'])}</h3><p><a href="{e(s['url'])}" target="_blank" rel="noopener">{e(s['url'])}</a></p><ol>{''.join(f'<li>{e(x)}</li>' for x in s['steps'])}</ol><p class="mu">기대: {e(' · '.join(s['expect']))}</p></section>''' for s in SCEN)
    les = ''.join(f'''<tr><td><a href="{e(x['url'])}" target="_blank" rel="noopener">{e(x['id'])}</a></td><td>{e(x['title'])}</td><td>{x['questions']}</td><td>{'실제 전신' if x['scene'] == 'REAL_BODY' else '전신 + 확대 개념'}</td><td>{x['evidence_sourced'] or ''}</td></tr>''' for x in lessons)
    w('evaluate.html', f'''<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex">
  <title>평가·시험 — NURSE FLOW 3D</title>
  <script src="js/theme.js"></script>
  <link rel="icon" href="favicon.ico" sizes="any">
  <link rel="stylesheet" href="css/tokens.css">
  <link rel="stylesheet" href="css/app.css">
  <style>.sc {{ border-top: 1px solid var(--c-line); padding: 10px 0; }} .sc h3 {{ margin: 0; font-size: 15px; }} .sc p, .sc ol {{ margin: 4px 0; }} .sc a, td a {{ color: var(--c-primary) !important; word-break: break-all; }} pre {{ background: var(--c-surface); border: 1px solid var(--c-line); padding: 12px; white-space: pre-wrap; max-height: 360px; overflow: auto; font-size: 12.5px; }} code {{ font-size: 13px; }} blockquote {{ margin: 0; padding: 12px 16px; background: var(--c-surface); border-left: 3px solid var(--c-primary); }}</style>
</head>
<body class="app">
<main class="in">
  <p class="mu crumb"><a href="index.html">NURSE FLOW 3D</a></p>
  <h1>평가·시험</h1>
  <p>사람과 GPT 같은 외부 평가자가 실제 화면을 시험하는 곳입니다. 아래 링크는 모두 평가 모드(<code>?eval=1</code>)라 실제 학습 기록을 바꾸지 않습니다. 자세한 방법: <a class="lnk" href="docs/evaluation/GPT_EVALUATION_GUIDE.md">평가 안내</a> · <a class="lnk" href="evaluation/manifest.json">manifest.json</a></p>
  <h2>GPT에게 줄 말</h2>
  <blockquote id="prompt">너는 간호학 학습 앱 NURSE FLOW 3D의 독립 평가자다. <span class="u">{SITE}evaluation/manifest.json</span> 을 읽고 시나리오 A~J를 하나씩 실행한 뒤 areas 13개를 0~5로 채점하라. 직접 실행하지 않은 것은 PASS로 적지 말고 NOT TESTED로 적어라. 의학 내용은 근거를 밝히고 없으면 UNVERIFIED로 적어라. 결과는 result_template 형식의 JSON 하나와 가장 먼저 고칠 세 가지를 한국어로 써라.</blockquote>
  <p><button class="btn" type="button" id="copy">복사</button></p>
  <h2>이 브라우저</h2>
  <pre id="env">확인 중…</pre>
  <h2>자동 시험</h2>
  <p class="row"><button class="btn pri" type="button" data-t="app">앱 화면</button><button class="btn" type="button" data-t="ux">사용성 A~G</button><button class="btn" type="button" data-t="leaks">정답 노출</button></p>
  <p class="mu small">화면이 잠시 다른 페이지로 덮입니다. 끝나면 결과가 아래에 나옵니다(앱 화면 약 1분, 사용성 약 3분, 정답 노출 약 4분).</p>
  <pre id="out" aria-live="polite">아직 실행하지 않았습니다.</pre>
  <p><button class="btn" type="button" id="save" hidden>결과 내려받기(JSON)</button></p>
  <h2>시나리오</h2>
  {rows}
  <h2>주소 값</h2><div class="sc"><dl class="kv" style="grid-template-columns: 200px 1fr">{''.join(f'<dt><code>{e(a)}</code></dt><dd>{e(b)}</dd>' for a, b in PARAMS)}</dl></div>
  <h2>콘솔 API</h2><div class="sc"><dl class="kv" style="grid-template-columns: minmax(200px, 340px) 1fr">{''.join(f'<dt><code>{e(a)}</code></dt><dd>{e(b)}</dd>' for a, b in API)}</dl></div>
  <h2>채점 영역</h2><div class="sc"><dl class="kv" style="grid-template-columns: 130px 1fr">{''.join(f'<dt>{e(b)}</dt><dd>{e(c)}</dd>' for a, b, c in AREAS)}</dl></div>
  <h2>콘텐츠 {len(lessons)}개</h2><div class="sc" style="overflow-x:auto"><table><thead><tr><th>id</th><th>제목</th><th>문제</th><th>장면</th><th>자료 근거</th></tr></thead><tbody>{les}</tbody></table></div>
  <h2>알고 있는 한계</h2><ul class="goal">{''.join(f'<li>{e(k)}</li>' for k in KNOWN)}</ul>
</main>
<script type="module">
const $ = (i) => document.getElementById(i);
const c = document.createElement('canvas'); const g = c.getContext('webgl2') || c.getContext('webgl'); const x = g && g.getExtension('WEBGL_debug_renderer_info');
const env = {{ userAgent: navigator.userAgent, viewport: innerWidth + 'x' + innerHeight, dpr: devicePixelRatio, touch: navigator.maxTouchPoints, webgl: !g ? 'NONE' : x ? g.getParameter(x.UNMASKED_RENDERER_WEBGL) : 'OK', reducedMotion: matchMedia('(prefers-reduced-motion: reduce)').matches }};
$('env').textContent = JSON.stringify(env, null, 1);
for (const u of document.querySelectorAll('.u')) u.textContent = new URL('evaluation/manifest.json', location.href).href;
$('copy').onclick = async () => {{ try {{ await navigator.clipboard.writeText($('prompt').innerText); $('copy').textContent = '복사했습니다'; }} catch (e) {{ getSelection().selectAllChildren($('prompt')); }} }};
const all = {{ env, results: {{}} }}; let busy = false;
for (const b of document.querySelectorAll('[data-t]')) b.onclick = async () => {{
  if (busy) return; busy = true; const k = b.dataset.t; $('out').textContent = k + ' 실행 중…';
  const log = []; const onStep = (t) => {{ log.push(t); $('out').textContent = log.slice(-30).join('\\n'); }};
  try {{ const m = await import(k === 'app' ? './tests/app-scenarios.js' : './tests/ux-scenarios.js'); all.results[k] = await (k === 'leaks' ? m.leaks({{ onStep }}) : m.run({{ onStep }})); }} catch (e) {{ all.results[k] = {{ error: String(e) }}; }}
  $('out').textContent = JSON.stringify(all.results, null, 1); $('save').hidden = false; document.body.dataset.done = k; busy = false;
}};
$('save').onclick = () => {{ const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([JSON.stringify(all, null, 1)], {{ type: 'application/json' }})); a.download = 'nurseflow-eval.json'; a.click(); }};
window.nfEvalPage = all;
</script>
</body>
</html>
''')
    print('evaluation', len(SCEN), 'scenarios', len(lessons), 'lessons')
    if '--pack' in sys.argv:
        pack()


def pack():
    out = os.path.join(ROOT, 'tools', 'out', 'gpt-eval')
    os.makedirs(out, exist_ok=True)
    tracked = set(subprocess.run(['git', '-c', 'core.quotepath=off', 'ls-files', '--cached', '--others', '--exclude-standard'], cwd=ROOT, capture_output=True, text=True, encoding='utf-8').stdout.split('\n'))
    want = ['docs/evaluation/GPT_EVALUATION_GUIDE.md', 'evaluation/manifest.json', 'llms.txt', 'evaluate.html', 'README.md', 'docs/FLOW_SPEC_v0.1.md', 'css/tokens.css', 'css/app.css', 'css/atlas-skin.css', 'css/play-skin.css', 'index.html', 'explorer.html', 'play.html', 'content/lessons/index.json', 'content/lessons/cardiovascular/blood-circulation.json', 'content/lessons/raas/raas.json']
    docs = ['STEP_07_FINAL_REPORT', 'STEP_07_COMPLETION_MATRIX', 'STEP_08_READINESS_REPORT', 'BLOOD_PRESSURE_CONTENT_VALIDATION', 'TERMINOLOGY_VALIDATION_REPORT', 'MECHANISM_REUSE_REPORT', 'REMAINING_LIMITATIONS', 'STEP_07B_REPORT', 'UNIFIED_DESIGN_SYSTEM', 'BRAND_IDENTITY_GUIDE', 'INTERACTION_SPEC', 'DESIGN_COMPARISON_UPDATED', 'UX_BEFORE_AFTER_REPORT', 'GAMEPLAY_EXPERIENCE_REPORT', 'RESPONSIVE_TEST_REPORT', 'UI_REGRESSION_TEST_REPORT', 'REMAINING_UI_LIMITATIONS', 'ACCESSIBILITY_REPORT']
    want += ['docs/development/' + d + '.md' for d in docs]
    want += [p for p in tracked if p.startswith(('js/app/', 'js/eval/', 'js/play/', 'js/atlas/', 'py/', 'docs/development/step07b/', 'docs/development/step07final/')) or p in ('tests/ux-scenarios.js', 'tests/app-scenarios.js')]
    want += [p for p in tracked if p.startswith('content/lessons/raas/')]
    z = os.path.join(out, 'NURSE_FLOW_GPT_EVAL.zip')
    n = 0
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as f:
        for p in sorted(set(want)):
            # Git이 무시하는 파일(비공개 폴더)은 넣지 않는다
            if p in tracked and os.path.isfile(os.path.join(ROOT, p)) and not p.startswith(('references/', 'raw-', 'tools/out')):
                f.write(os.path.join(ROOT, p), p)
                n += 1
            else:
                print('건너뜀', p)
        for extra in ('test-results.json',):
            q = os.path.join(out, extra)
            if os.path.isfile(q):
                f.write(q, extra)
                n += 1
    print('pack', n, round(os.path.getsize(z) / 1e6, 1), 'MB', z)


main()
