# STEP 07 대표 콘텐츠 자료 대조·경로·구조 보고서 생성 (개발 도구, 수업 범위 밖)
# 실행: python tools/content/make_flagship_reports.py
import csv
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = lambda *a: os.path.join(ROOT, *a)
D = P('docs', 'development')
jl = lambda p: json.load(open(p, encoding='utf-8'))
KIND = {'guide': '가이드', 'memory': '암기', 'reasoning': '추론'}
# 실제로 이미지를 연 그림(2D 그림 대조. 3D 형태 검증이 아니다)
FIG = {'R.AT p183': '그림 15-2 판막의 모양, 그림 15-3', 'R.HA6 p5': '심장주기 그림 ①–⑤', 'R.AT p74': '폐순환·기체교환 본문(그림 14-5는 환기)'}


def w(name, text):
    open(os.path.join(D, name), 'w', encoding='utf-8', newline='\n').write(text.rstrip() + '\n')


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    L = jl(P('content', 'lessons', 'cardiovascular', 'blood-circulation.json'))
    al = jl(P('tools', 'references', 'evidence_src.json'))['refs']
    pn = {p['path_id']: p for p in jl(P('content', 'anatomy', 'cardiovascular', 'paths-flagship.json'))['paths']}
    st = {s['anatomical_id']: s for s in jl(P('content', 'anatomy', 'cardiovascular', 'structures-flagship.json'))['structures']}
    rows = []
    for n in L['nodes']:
        items = [('guide', n)] + [(m, {**n, **v}) for m, v in n.get('variants', {}).items()]
        for m, q in items:
            lc = q.get('lecture_check') or n['lecture_check']
            for r in lc['refs']:
                a, page = r.split(' ', 1)
                rows.append([n['node_id'], n['name_ko'], KIND[m], (q.get('question') or {}).get('kind', 'typing'), al[a]['label'], al[a]['source_type'], page, FIG.get(r, ''), 'FIGURE_CHECKED' if r in FIG and r != 'R.AT p74' else ('TEXTBOOK_CHECKED' if al[a]['source_type'] == 'TEXTBOOK' else 'LECTURE_CHECKED'), '; '.join(lc.get('unconfirmed', []))])
    with open(os.path.join(D, 'CARDIOVASCULAR_TEXTBOOK_MAPPING.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        c = csv.writer(f)
        c.writerow(['node_id', '구조', '모드', '문제 종류', '자료', '자료 종류', 'PDF 쪽', '연 그림', '대조 상태', '자료에서 확인하지 못한 것'])
        c.writerows(rows)
    # 경로
    use = {}
    for e in L['edges']:
        if e.get('path_id'):
            use.setdefault(e['path_id'], []).append(e['edge_id'])
    seg = []
    for e in L['edges']:
        kind = e.get('transition_type', 'move')
        p = pn.get(e.get('path_id'))
        what = '개념(제자리, 이동 없음)' if kind == 'jump' else f"장면 전환 → {e['scale']['scene_id']}" if kind == 'scene' else ('개념 장면 안 이동' if e.get('path_id', '').startswith('micro.') else f"3D 경로 {e['path_id']}")
        status = p['verification_status'] if p else 'CONCEPTUAL' if kind != 'jump' else 'CONCEPT'
        gate = e.get('pre_timeline_id', '') or '-'
        seg.append(f"| {e['edge_id']} | {e['source_node']} → {e['target_node']} | {what} | {status} | {gate} |")
    pr = []
    for pid in use:
        p = pn.get(pid)
        if not p:
            continue
        g = p.get('geometry_check') or {}
        pr.append(f"| {pid} | {p['name_ko']} | {len(p['points'])} | {p['verification_status']} | 밖 {g.get('outside_ratio', '-')} · 둘러싸임 {g.get('enclosed_ratio', '-')} | {p.get('notes', '')[:150]} |")
    w('CARDIOVASCULAR_PATH_AUDIT.md', f'''# 혈액순환 경로 감사 (STEP 07)

- 좌표계는 BodyParts3D 하나다. 새 점을 손으로 찍지 않았다. 이어 붙인 경로(cv.fl.*)는 STEP 04의 중심선 점만 쓴다.
- 기하 검사: 실제 play.html에서 `checkPathGeometryAsync`로 경로마다 121점을 검사했다(14개 경로 모두 메시 밖 0, 둘러싸임 1.0). 외부 표면 메시 기준이며 **내강 검증이 아니다**.
- 이음매: 대동맥 → 엉덩동맥 6.1 mm, 대동맥 → 팔머리동맥 7.1 mm, 팔머리 → 빗장밑 4.4 mm, 엉덩정맥 → 하대정맥 6.2 mm, 팔머리정맥 → 상대정맥 4.3 mm. 이어진 혈관 안쪽의 점 사이 거리이며 혈관 밖을 지나는 직선은 없다.
- 확인되지 않아 잇지 않은 곳: 넙다리동맥 끝 ↔ 넙다리정맥 시작(약 19 mm), 위팔동맥 끝 ↔ 자쪽피부정맥(약 39 mm) — 실제 모세혈관이 없어 개념 장면으로 건너간다. 허파 안 동맥 끝 ↔ 폐정맥 시작도 같다.
- 혈류 방향: 동맥은 심장에서 멀어지고 정맥은 심장으로 들어온다(경로 시작·끝 구조로 확인).
- 폐동맥은 오른쪽만, 폐정맥은 오른위폐정맥만 따라간다. 혈액은 기관지로 들어가지 않는다.

## 구간

| Edge | 노드 | 이동 | 상태 | 이동 앞 판막 |
|---|---|---|---|---|
''' + '\n'.join(seg) + '\n\n## 3D 경로\n\n| 경로 | 이름 | 점 | 상태 | 기하 검사 | 비고 |\n|---|---|---|---|---|---|\n' + '\n'.join(pr))
    # 구조
    need = [('우심방', 'cv.right_atrium'), ('우심실', 'cv.right_ventricle'), ('좌심방', 'cv.left_atrium'), ('좌심실', 'cv.left_ventricle'), ('삼첨판', 'cv.valve.tricuspid'), ('폐동맥판', 'cv.valve.pulmonary'), ('승모판', 'cv.valve.mitral'), ('대동맥판', 'cv.valve.aortic'),
            ('심실사이막', 'cv.interventricular_septum'), ('우심실 벽', 'cv.right_ventricle.wall'), ('좌심실 벽', 'cv.left_ventricle.wall'), ('우심방 벽', 'cv.right_atrium.wall'), ('좌심방 벽', 'cv.left_atrium.wall'), ('유두근', 'cv.papillary_muscles'), ('상대정맥', 'cv.superior_vena_cava'), ('하대정맥', 'cv.inferior_vena_cava'),
            ('폐동맥줄기', 'cv.pulmonary_trunk'), ('폐동맥', 'cv.pulmonary_arteries'), ('폐정맥', 'cv.pulmonary_veins'), ('대동맥', 'cv.aorta')]
    sr = []
    for ko, sid in need:
        s = st[sid]
        sr.append(f"| {ko} | {sid} | {len(s['objects'])} | {', '.join(sorted({x['asset_id'] for x in s['objects']}))} | {s['verification_status'][:60]} |")
    total = len(L['nodes'])
    vs = {m: sum(1 for n in L['nodes'] if m in n.get('variants', {})) for m in ('memory', 'reasoning')}
    w('CARDIOVASCULAR_CONTENT_VALIDATION.md', f'''# 혈액순환 콘텐츠 검증 (STEP 07)

- 노드 {total}개(한 번에 지나는 단계 24), Edge {len(L['edges'])}개. 모드별 문제: 암기 {vs['memory']}개, 추론 {vs['reasoning']}개를 따로 둔다. 자료 대조 행 {len(rows)}개는 `CARDIOVASCULAR_TEXTBOOK_MAPPING.csv`.
- 모든 문제에 자료 별칭과 PDF 쪽이 있다. 다리·팔 혈관의 이름 순서처럼 자료에서 확인하지 못한 것은 노드마다 적었다(원본 모델 연결과 일반 해부학).
- 이미지로 연 그림: {'; '.join(f'{k} {v}' for k, v in FIG.items())}. 나머지 쪽은 글자(스캔은 글자 인식)로 읽었다.
- 수업 녹음 전사본에는 이 주제의 내용을 찾지 못했다(시간대 기록 없음).
- 교재 612–613쪽은 스캔 자료에 없다(수축기 자세한 설명 미확인).

## 자료끼리 다른 곳 (`SOURCE_CONFLICT_REPORT.md`)

- C7 폐 모세혈관 이산화탄소 분압: 성인간호 교재 45, 기본간호 교재 46 mmHg → 숫자를 문제로 내지 않는다.
- C8 심실 이완 초기: 성인간호 교재는 방실판막도 닫힘(등용적), 건강사정 강의 그림 ④의 표는 열림으로 적고 그림은 닫혀 있다 → 교재를 따른다.

## 심장 구조(실제 모델 확인)

| 구조 | ID | 메시 수 | 자산 | 상태 |
|---|---|---|---|---|
''' + '\n'.join(sr) + '''

- 힘줄끈은 방실판막 첨판 element 안에 들어 있다(독립 메시 아님). 심실사이막·자유벽은 심실 벽 한 덩어리(FJ2428)를 기하로 나눈 영역이다.
- 판막 개폐는 첨판의 경첩 회전, 심실 수축은 내강 중심 쪽으로 당기는 근사다. 실제 첨판 변형·심근 수축 모양이 아니다.
- 방실판막(힘줄끈·유두근 있음)과 반달판막(없음)의 모양 차이는 교재 그림 15-2와 대조했다(2D 그림 대조).
- 전도계, 관상순환 경로, 심방 수축 변형은 없다.

## 검증 수준

| 구분 | 상태 |
|---|---|
| 기하 검사 | 경로 14개 통과(표면 기준) |
| 교재·강의 대조 | 문제 전부(미확인 항목 따로 표시) |
| 그림 대조 | 2쪽 |
| 전문가 검토 | 없음(EXPERT_REVIEW_PENDING) |
''')
    print('대조 행', len(rows), '경로', len(pr), '구조', len(sr))


if __name__ == '__main__':
    main()
