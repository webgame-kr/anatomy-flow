# STEP 05-B: 전신 모델 라이브러리 확보율·누락·좌표 감사 (개발 도구, 수업 범위 밖)
# 입력: content/anatomy/atlas/{structures,library,scene}.json, Registry coverage.json, tools/anatomy/b05_checklist.json,
#       tools/out/b05/{library_plan,build_state,za_library_report}.json
# 출력: content/anatomy/registry/coverage/model-library.json (coverage.html이 읽음)
#       docs/development/ANATOMY_MODEL_COVERAGE.md · ANATOMY_MODEL_GAPS.md · ANATOMY_COORDINATE_AUDIT.md
# 원칙: 기준 목록 일치는 이름(정규식) 검사일 뿐 해부학 검증이 아니다. 파일 수와 구조 수를 나눈다. 100%를 인체 전체 완성으로 쓰지 않는다.
import collections
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

ROOT = common.ROOT
B05 = os.path.join(ROOT, 'tools', 'out', 'b05')
DOCS = os.path.join(ROOT, 'docs', 'development')
ATLAS = os.path.join(ROOT, 'content', 'anatomy', 'atlas')
LAYER_KO = {}


def main():
    structs = common.jload(os.path.join(ATLAS, 'structures.json'))['structures']
    lib = common.jload(os.path.join(ATLAS, 'library.json'))
    scene = common.jload(os.path.join(ATLAS, 'scene.json'))
    cov = common.jload(os.path.join(common.REG, 'coverage', 'coverage.json'))
    chk = common.jload(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'b05_checklist.json'))
    plan = common.jload(os.path.join(B05, 'library_plan.json'))
    state = common.jload(os.path.join(B05, 'build_state.json'))['packages']
    za = common.jload(os.path.join(B05, 'za_library_report.json'))
    for l in scene['layers']:
        LAYER_KO[l['id']] = l['name_ko']
    models = [s for s in structs if s['kind'] == 'model']
    groups = [s for s in structs if s['kind'] == 'group']
    t = cov['totals']

    # ---- 요약 수치 (요구서 22장) ----
    registry_backed = [s for s in models if not s['anatomical_id'].startswith('za.')]
    summary = {
        'registry_concepts': t['concepts'],
        'source_model_confirmed': t['source_confirmed'],
        'source_downloaded': t['downloaded'],
        'glb_converted_concepts': t['glb_converted'],
        'engine_integrated_concepts': t['integrated'],
        'integrated_by_element_coverage': t['integrated_by_element_coverage'],
        'atlas_model_structures': len(models),
        'atlas_model_structures_registry': len(registry_backed),
        'atlas_model_structures_unmapped_za': len(models) - len(registry_backed),
        'atlas_group_structures': len(groups),
        'independently_selectable_structures': sum(1 for s in models if s['selectable']),
        'in_whole_body_coordinates': sum(1 for s in models if s['coordinate_frame'] in ('bp3d', 'za_translated_to_bp3d')),
        'standalone_scene_only': 0,
        'missing_concepts': t['missing'],
        'conceptual_models': t['conceptual'],
        'license_pending_objects': t['source_license_needs_object_check'],
        'expert_reviewed': 0,
        'model_files_library': len(lib['assets']),
        'model_nodes_library': lib['counts']['nodes'],
        'model_files_deployed_total': t['model_files_deployed'],
        'triangles_library': sum(a['triangles'] for a in lib['assets']),
        'bytes_library': sum(a['file_size'] for a in lib['assets']),
        'composite_alternates_hidden': sum(1 for s in models if 'alternates' in s['layer_groups']),
        'default_hidden_membranes': sum(1 for s in models if s.get('default_hidden')),
    }
    # ---- 레이어(계통)별 ----
    layers = collections.OrderedDict()
    for l in scene['layers']:
        ms = [s for s in models if l['id'] in s['layer_groups']]
        aset = [a for a in lib['assets'] if l['id'] in a['layers']]
        layers[l['id']] = {'name_ko': l['name_ko'], 'system': l['system'], 'model_structures': len(ms),
                           'nodes': sum(len(s['objects']) for s in ms), 'triangles': sum(s['triangle_count'] for s in ms),
                           'files': len(aset), 'bytes': sum(a['file_size'] for a in aset), 'default_visible': l['visible'],
                           'sources': sorted({x for s in ms for x in s['source'].split(' + ')})}
    # ---- 기준 목록 ----
    # 원본 이름(BodyParts3D element 이름, Z-Anatomy 객체 이름)도 함께 본다 — Registry 이름과 다를 수 있다
    src_name = {}
    for f, r in plan['elements'].items():
        src_name[f] = r['name_en'] or ''
    for p in za['packages']:
        for n in p['nodes']:
            src_name[n['node']] = n['za_object']
    names = []
    for s in models:
        objs = ' | '.join(src_name.get(o['node'], o['node']) for o in s['objects'])
        names.append((s, f"{s['name_en']} || {objs}".lower()))
    checklist = collections.OrderedDict()
    for system, items in chk['systems'].items():
        rows = []
        for it in items:
            label, pat, need = it[0], it[1], it[2]
            if pat.startswith('__flag'):
                hits = []
            else:
                rx = re.compile(pat, re.I)
                hits = [s for s, n in names if rx.search(n)]
            status = 'PRESENT' if len(hits) >= need else ('PARTIAL' if hits else 'MISSING')
            row = {'item': label, 'pattern': pat, 'min': need, 'matched': len(hits), 'status': status,
                   'examples': sorted({h['name_ko'] for h in hits})[:6], 'sources': sorted({x for h in hits for x in h['source'].split(' + ')})}
            if len(it) > 3 and status != 'PRESENT':
                row.update({'gap_category': it[3], 'gap_reason': it[4], 'next_step': it[5]})
            elif status != 'PRESENT':
                row.update({'gap_category': 'NOT_IN_SOURCE' if not hits else 'NOT_SEPARABLE',
                            'gap_reason': '이름 기준 목록 일치 수가 부족(원본 이름이 다를 수 있음 → 검토 필요).', 'next_step': '이름 재검색'})
            rows.append(row)
        checklist[system] = rows
    sys_rate = {}
    for system, rows in checklist.items():
        p = sum(1 for r in rows if r['status'] == 'PRESENT')
        pa = sum(1 for r in rows if r['status'] == 'PARTIAL')
        sys_rate[system] = {'items': len(rows), 'present': p, 'partial': pa, 'missing': len(rows) - p - pa,
                            'present_pct': round(100 * p / len(rows), 1)}
    out = {'generated': common.TODAY, 'generated_by': 'tools/anatomy/library_coverage.py',
           'note': '파일 수와 구조 수는 다르다. 기준 목록은 요구서 8장 최소 범위이며 이름(정규식) 일치만 본다 — 해부학 검증 아님. 확보율 100%는 그 목록 안의 비율이다.',
           'summary': summary, 'layers': layers, 'checklist_rate': sys_rate, 'checklist': checklist,
           'unmapped_za_objects': lib['unmapped_za_objects']}
    common.jdump(os.path.join(common.REG, 'coverage', 'model-library.json'), out)

    # ---- ANATOMY_MODEL_COVERAGE.md ----
    L = ['# 전신 해부학 모델 확보 현황 (STEP 05-B)', '',
         f'생성: `tools/anatomy/library_coverage.py` ({common.TODAY}). 수치는 실제 파일·데이터에서 센 값이다. 의학적 검토 전.', '',
         '- 파일 수 ≠ 구조 수: GLB 하나에 노드(구조) 여러 개가 들어 있다.',
         '- 기준 목록 일치는 이름 검사(정규식)이며 해부학 검증이 아니다.',
         '- 100%는 그 기준 목록 안의 비율이다. 인체 전체 완성을 뜻하지 않는다.', '',
         '## 1. 요약', '', '| 항목 | 값 |', '|---|---|']
    ko = {'registry_concepts': 'Registry 해부학 개념', 'source_model_confirmed': '원본 모델 확인 개념', 'source_downloaded': '원본 다운로드 개념',
          'glb_converted_concepts': 'GLB 변환 개념(Registry)', 'engine_integrated_concepts': '엔진 연결 개념(Registry INTEGRATED)',
          'integrated_by_element_coverage': '  └ 그중 element 포함으로 센 것', 'atlas_model_structures': 'Atlas 모델 구조(선택 단위)',
          'atlas_model_structures_registry': '  └ Registry 개념과 연결', 'atlas_model_structures_unmapped_za': '  └ Registry 밖(Z-Anatomy 객체, 매핑 검토)',
          'atlas_group_structures': 'Atlas 상위 구조(Registry 관계로 묶음)', 'independently_selectable_structures': '독립 선택 가능 구조',
          'in_whole_body_coordinates': '전신 좌표에 통합된 구조', 'standalone_scene_only': '독립 장면에서만 쓰는 구조',
          'missing_concepts': '모델 없는 개념(Registry MISSING)', 'conceptual_models': '개념 모델 구조', 'license_pending_objects': '라이선스 개별 확인 대기',
          'expert_reviewed': '전문가 검토 완료', 'model_files_library': '라이브러리 GLB 파일', 'model_nodes_library': '라이브러리 노드',
          'model_files_deployed_total': '배포 GLB 전체(기존 포함)', 'triangles_library': '라이브러리 삼각형', 'bytes_library': '라이브러리 파일 크기(byte)',
          'composite_alternates_hidden': '복합 대체 표면(기본 숨김)', 'default_hidden_membranes': '덮는 막(기본 숨김)'}
    for k, v in summary.items():
        L.append(f'| {ko.get(k, k)} | {v:,} |')
    L += ['', '## 2. 레이어(계통)별 모델', '', '| 레이어 | 계통 | 모델 구조 | 노드 | 삼각형 | 파일 | 크기(MB) | 기본 표시 | 출처 |', '|---|---|---|---|---|---|---|---|---|']
    for lid, x in layers.items():
        L.append(f"| {x['name_ko']} | {x['system'] or '-'} | {x['model_structures']} | {x['nodes']} | {x['triangles']:,} | {x['files']} | {x['bytes'] / 1e6:.2f} | {'예' if x['default_visible'] else '아니오'} | {', '.join(x['sources'])} |")
    L += ['', '## 3. 기준 목록(요구서 8장) 확보율', '', '| 계통 | 항목 | 있음 | 일부 | 없음 | 있음 비율 |', '|---|---|---|---|---|---|']
    for system, r in sys_rate.items():
        L.append(f"| {common.SYSTEM_KO[system]} | {r['items']} | {r['present']} | {r['partial']} | {r['missing']} | {r['present_pct']}% |")
    for system, rows in checklist.items():
        L += ['', f'### {common.SYSTEM_KO[system]}', '', '| 구조 | 상태 | 일치 수 | 예 | 출처 |', '|---|---|---|---|---|']
        for r in rows:
            st = {'PRESENT': '있음', 'PARTIAL': '일부', 'MISSING': '없음'}[r['status']]
            L.append(f"| {r['item']} | {st} | {r['matched']}/{r['min']} | {', '.join(r['examples'][:4])} | {', '.join(r['sources'])} |")
    open(os.path.join(DOCS, 'ANATOMY_MODEL_COVERAGE.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')

    # ---- ANATOMY_MODEL_GAPS.md ----
    cat_ko = chk['gap_categories']
    G = ['# 미확보 모델 보고 (STEP 05-B Gap Report)', '',
         f'생성: `tools/anatomy/library_coverage.py` ({common.TODAY}). 기준은 요구서 8장 최소 목록. "없음·일부" 항목만 적는다.', '',
         '- 조사한 자료: BodyParts3D 4.0 isa/partof 전체 OBJ 2,234개(머리글·IS-A 조상·이름).',
         '- 조사한 자료: Z-Anatomy Startup.blend 객체 7,184개(STEP 04-B+ 목록, 컬렉션·라이선스).',
         '- 조사한 자료: Registry(Uberon·FMA·HRA 참조 장기).',
         '- 임의 형상을 실제 장기처럼 만들지 않았다. 개념 모델이 필요한 항목은 "개념 모델 제작 필요"로 적었다.', '',
         '| 계통 | 구조 | 상태 | 분류 | 조사 결과·원인 | 대체·향후 방법 | 우선순위 |', '|---|---|---|---|---|---|---|']
    prio_hi = {'갑상샘', '척수', '난소', '자궁', '심장 전도계', '심실중격', '대표 림프관', '가슴림프관', '신피질', '신수질'}
    gaps = 0
    for system, rows in checklist.items():
        for r in rows:
            if r['status'] == 'PRESENT':
                continue
            gaps += 1
            pr = '높음' if r['item'] in prio_hi else '보통'
            G.append(f"| {common.SYSTEM_KO[system]} | {r['item']} | {'일부' if r['status'] == 'PARTIAL' else '없음'} | {cat_ko.get(r.get('gap_category'), r.get('gap_category'))} | {r.get('gap_reason', '')} | {r.get('next_step', '')} | {pr} |")
    G += ['', f'총 {gaps}개 항목.', '',
          '## Registry 밖 Z-Anatomy 객체 (매핑 필요)', '',
          f"Z-Anatomy 객체 {len(lib['unmapped_za_objects'])}개는 Registry(Uberon·BodyParts3D FMA)에 같은 이름의 개념이 없어 내부 ID `za.<이름>`으로 표시했다.",
          '대부분 신경 가지와 림프절 이름이다. 외부 ID를 만들지 않았다. STEP 05-D에서 FMA 전체 목록과 대조한다.', '',
          '| 자산:노드 | Z-Anatomy 객체 | 내부 ID |', '|---|---|---|']
    for u in lib['unmapped_za_objects'][:400]:
        G.append(f"| `{u['node']}` | {u['object']} | `{u['internal_id']}` |")
    G += ['', '## 원본에 있지만 기본으로 숨긴 것', '',
          '- 복합 대체 표면: 부분 element들과 표면이 80% 이상 겹친다. 대체 표면 레이어에 둔다(삭제하지 않음).',
          '  - 이자 전체, 복강동맥, 위창자간막동맥, 좌·우 문맥, 콩팥동맥, 이자관 가지 등',
          '- 다른 장기를 덮는 막: 가슴막, 큰·작은그물막, 창자간막, 척수경막. 목록에서 켤 수 있다.']
    open(os.path.join(DOCS, 'ANATOMY_MODEL_GAPS.md'), 'w', encoding='utf-8').write('\n'.join(G) + '\n')

    # ---- ANATOMY_COORDINATE_AUDIT.md ----
    rt = max(r['roundtrip']['max_bbox_diff_m'] for r in state.values())
    hb = max((e['header_bbox_max_diff_mm'] or 0) for r in state.values() for e in r['elements'])
    mism = sum(1 for r in state.values() for e in r['elements'] if e['triangles'] != e['obj_triangles'] or e['vertices'] != e['obj_vertices'])
    C = ['# 해부학 모델 좌표 감사 (STEP 05-B)', '', f'생성: `tools/anatomy/library_coverage.py` ({common.TODAY}). 측정값만 적는다. 해부학 검증이 아니다.', '',
         '## 1. 공통 좌표계', '',
         '- 기준 좌표계는 BodyParts3D 4.0 원본 좌표다.',
         '  - 원본: mm, +X = 환자 왼쪽, −Y = 앞, +Z = 위',
         '  - 장면(glTF): m, +X = 환자 왼쪽, +Y = 위, +Z = 앞',
         '  - 변환: glTF (x, y, z) = (X, Z, −Y) × 0.001',
         '- 원점은 BodyParts3D 원점(발바닥 근처) 그대로다. 장기별 중심 이동이나 크기 정규화는 하지 않았다.',
         '- 축 변환은 glTF 내보내기(export_yup)에서 한 번만 한다.',
         '- OBJ 불러오기 축 자체 검사: 첫 정점 오차 0.000007 mm.', '',
         '| 출처 | 원본 단위 | 축 | 적용 회전 | 적용 이동 | 적용 배율 | 정합 대상 | 정합 상태 |', '|---|---|---|---|---|---|---|---|',
         '| BodyParts3D 4.0 isa (64 패키지) | mm | +X 왼쪽, −Y 앞, +Z 위 | 없음(내보내기 Y-up만) | 없음 | 0.001 | 기준 | 원본 좌표 그대로 |',
         f"| Z-Anatomy (패키지 {len(za['packages'])}개 + 폐엽) | m(Blender) | Z-up | 없음(내보내기 Y-up만) | −T = (−0.0013, −0.0975, −0.0643) m | 1 | BodyParts3D | 평행 이동만, 아래 거리 검사 |",
         '', '## 2. BodyParts3D 변환 검사 (element 2,229개)', '',
         f'- 정점·삼각형 수가 원본 OBJ와 다른 element: {mism}개.',
         f'- 원본 머리글 경계 상자와의 최대 차이: {hb} mm.',
         f'- GLB 왕복 검사(Draco 압축 후 다시 불러와 노드별 경계 상자 비교)의 최대 차이: {rt * 1000:.3f} mm.',
         '- 동일 형상 element 5쌍: 하나만 변환하고, 나머지는 `DUPLICATE_GEOMETRY`로 기록했다.', '',
         '## 3. Z-Anatomy 정렬 거리 검사', '',
         '- 방법: Z-Anatomy 신경(−T 적용) 정점에서 같은 쪽 BodyParts3D 동맥 표면 정점까지의 거리. 동맥의 높이 범위 안에서만 잰다.',
         '- 기대 범위는 일반 해부 지식이다. 의학 검토가 아니다.', '',
         '| Z-Anatomy | BodyParts3D | 표본 | 중앙값 mm | 10% | 90% | 기대 |', '|---|---|---|---|---|---|---|']
    for c in za['alignment_checks']:
        C.append(f"| {c['za']} | {c['bp3d_name']} ({c['bp3d']}) | {c.get('samples', '-')} | {c.get('median_mm', '-')} | {c.get('p10_mm', '-')} | {c.get('p90_mm', '-')} | {c['expect']} |")
    C += ['', '- 폐엽(STEP 05-A 측정): BodyParts3D 기관지 정점의 87.5~94.5%가 폐엽 안에 있다.', '',
          '## 4. 판단', '',
          '- Z-Anatomy는 BodyParts3D를 바탕으로 만든 모델이다. 그래서 평행 이동 T 하나로 정렬된다(같은 표본).',
          '- 다른 표본(HRA 등)은 같은 인체라고 가정하지 않았다. 이번 단계에서 전신 장면에 넣지 않았다.',
          '- 정합 상태: Z-Anatomy 자산은 `ALIGNED_BY_TRANSLATION (기하 거리 검사)`. 해부학 정합 검토는 전문가 검토 전이다.',
          '- 기존 혈액순환 콘텐츠(Anchor·Path)는 `content/anatomy/cardiovascular/` 장면과 기존 GLB를 그대로 쓴다.',
          '  - Atlas 패키지는 새 파일이므로 기존 좌표·ID를 바꾸지 않았다.',
          '  - 두 장면 모두 BodyParts3D 원본 좌표라서 같은 위치에 겹친다.', '',
          '## 5. 영역 상자(카메라 보기)', '', '| 보기 | 상자 min | 상자 max |', '|---|---|---|']
    for v in scene['views']:
        if v.get('box'):
            C.append(f"| {v['name_ko']} | {v['box'][0]} | {v['box'][1]} |")
    C += ['', '- 영역은 경계 상자 중심으로 정한 패키지·카메라용 구분(GEOMETRY_DERIVED)이다. 해부학 영역 판정이 아니다.']
    open(os.path.join(DOCS, 'ANATOMY_COORDINATE_AUDIT.md'), 'w', encoding='utf-8').write('\n'.join(C) + '\n')
    print(json.dumps({k: summary[k] for k in ('atlas_model_structures', 'atlas_group_structures', 'engine_integrated_concepts', 'model_files_library')}, ensure_ascii=False))
    print({k: (v['present'], v['partial'], v['missing']) for k, v in sys_rate.items()})


if __name__ == '__main__':
    main()
