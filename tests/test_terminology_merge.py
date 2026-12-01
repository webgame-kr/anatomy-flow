# 한글 매핑 병합 시험 (STEP 06-C): 확정 이름 보호, 후보 분리, 정답 별칭 미등록, 좌우 구분, 비공개
import glob
import json
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
passed = 0
failed = 0


def check(name, ok):
    global passed, failed
    if ok:
        passed += 1
        print('[통과] ' + name)
    else:
        failed += 1
        print('[실패] ' + name)


def read(*p):
    f = open(os.path.join(ROOT, *p), encoding='utf-8')
    d = json.load(f)
    f.close()
    return d


A = read('content', 'anatomy', 'terminology', 'atlas-terms.json')
R = read('content', 'anatomy', 'terminology', 'registry-terms.json')
CF = A['confirmed_statuses']
ids = set(read('content', 'anatomy', 'registry', 'mappings', 'id_map.json').get('ids', {}).values()) if False else set()
concepts = {}
for f in glob.glob(os.path.join(ROOT, 'content', 'anatomy', 'registry', 'concepts', '*.json')):
    d = json.load(open(f, encoding='utf-8'))
    for c in d['concepts']:
        concepts[c['anatomical_id']] = c
atlas = set()
for s in read('content', 'anatomy', 'atlas', 'structures.json')['structures']:
    atlas.add(s['anatomical_id'])

check('입력 17,952 = Registry 17,419 + Atlas 533', R['stats']['input'] == 17952 and R['stats']['registry'] == 17419 and R['stats']['atlas_only'] == 533)
check('새 이름의 ID는 모두 Registry·Atlas에 있다', len([i for i in R['terms'] if i not in concepts and i not in atlas]) == 0)
already = [i for i in R['terms'] if i in A['terms'] and len([x for x in A['terms'][i]['st'] if x in CF]) > 0]
check('이미 확정된 구조를 다시 세지 않는다', len(already) == 0)
check('기존 확정 이름 841개 그대로', A['stats']['standard_name_itself_confirmed'] == 841)
bad = [i for i, t in R['terms'].items() if len(t['st']) == 0 or len([x for x in t['st'] if x not in CF]) > 0 or len(t['src']) == 0]
check('새 확정에는 근거 상태와 출처가 있다', len(bad) == 0)
check('충돌 보류 24개는 확정하지 않는다', len([i for i in R['terms'] if 'CONFLICT_PENDING' in A['terms'].get(i, {}).get('st', [])]) == 0)
check('전문가 검토로 올리지 않는다', len([i for i, t in R['terms'].items() if t['expert_reviewed']]) == 0)
check('신규 라틴어 0', R['stats']['latin_new'] == 0)
check('한글 이름만', len([i for i, t in R['terms'].items() if not re.search('[가-힣]', t['cf'][0])]) == 0)
side = [i for i, t in R['terms'].items() if (re.search(r'\bleft\b', t['en']) and not re.match('왼|좌', t['cf'][0])) or (re.search(r'\bright\b', t['en']) and not re.match('오른|우', t['cf'][0]))]
check('좌우 구조의 이름에 좌우가 있다', len(side) == 0)
# 정답 별칭: 매핑이 콘텐츠의 허용 정답을 바꾸지 않았다(병합 도구는 lessons를 쓰지 않는다)
src = open(os.path.join(ROOT, 'tools', 'anatomy', 'merge_korean_mapping.py'), encoding='utf-8').read()
check('병합 도구가 콘텐츠·Registry 원본을 쓰지 않는다', "'lessons'" not in src and "open(P('content', 'anatomy', 'registry'" not in src)
# 퀴즈 문제 은행에 새 후보가 들어가지 않았다
L = read('content', 'anatomy', 'atlas', 'learning.json')
quiz = json.dumps(L.get('quiz', {}), ensure_ascii=False)
check('미검증 후보 상태가 퀴즈에 없다', 'CHATGPT' not in quiz and 'CANDIDATE_NEW' not in quiz)
# 비공개: 후보 파일은 Git에 들어가지 않는다
r = subprocess.run(['git', 'check-ignore', 'raw-data/terminology-mapping/ko_candidates.json', 'tools/out/b08/map/x.csv'], cwd=ROOT, capture_output=True, text=True)
check('후보 파일은 Git 제외', len(r.stdout.strip().split('\n')) == 2)
pub = json.dumps(R, ensure_ascii=False)
check('공개 파일에 후보 상태 문구가 없다', 'CHATGPT' not in pub and 'REVIEW_ONLY' not in pub and '.pdf' not in pub)
cand = os.path.join(ROOT, 'raw-data', 'terminology-mapping', 'ko_candidates.json')
if os.path.exists(cand):
    c = json.load(open(cand, encoding='utf-8'))
    check('후보 17,111개 모두 REVIEW_ONLY', c['count'] == 17111 and len([i for i, v in c['items'].items() if v['apply_policy'] != 'REVIEW_ONLY']) == 0)
print('통과 {}개, 실패 {}개'.format(passed, failed))
