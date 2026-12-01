# 한글 용어 매핑 통합 보고 (STEP 06-C)

입력: 사용자가 준 매핑 ZIP(ChatGPT 1차 결과). README의 규칙을 따랐다.

## 병합 절차

| 순서 | 결과 |
|---|---|
| 원본 백업 | `raw-data/terminology-mapping/backup`(비공개) |
| 입력 행·ID 고유성 | 17,952행 모두 고유 |
| Registry·Atlas와 ID 대조 | 빠진 ID 0, 모르는 ID 0, 영문명 바뀜 0 |
| 원본 열 바뀜 | 0(입력 CSV의 원본 열이 우리가 내보낸 값과 모두 같음) |
| 기존 확정 841개 | 그대로. 다른 값 0 |
| 후보 분리 | 17,111개를 비공개 파일에 REVIEW_ONLY로 저장(이름이 있는 후보 10,921개) |
| 충돌 24개 | 자동 적용하지 않음 |
| 정답 별칭 | 추가 0. 퀴즈·콘텐츠의 허용 정답을 바꾸지 않음 |
| 회귀 | `tests/test_terminology_merge.py` 15개 통과 |

보호한 칸: anatomical_id, name_ko, ko_confirmed, name_en, name_latin, terminology_status, evidence_refs, answer_aliases, Asset·Anchor·Port·Path.

## 검증 결과

| 항목 | 수 |
|---|---|
| 검사한 자료 쪽 | 5,506 |
| 새로 확인된 구조 | **463** |
| 그중 ChatGPT 신규 후보에서 | 318 |
| 그중 3D 모형이 있는 구조 | 119 |
| 표시 이름 자체가 확인된 것 | 438 (나머지는 다른 이름만) |
| 짝이 맞지만 사람이 보고 뺀 것 | 16 (비교해부·일반 낱말·범위가 다른 이름) |
| 교재가 후보와 다른 이름을 쓰는 것 | 391 (검토 목록, 비공개) |
| 확인된 구조(이전 927 + 이번) | 1,390 / 17,952 (7.74%) |
| 표시 이름 확정(이전 841 + 이번) | 1,279 / 17,952 (7.12%) |
| 새 라틴어 | 0 (원본 EXTERNAL_REFERENCE 373개 재사용만) |
| 전문가 검토 | 0 |

확정 기준은 두 가지다. (1) 같은 쪽 안에 영어 이름(또는 정확 동의어)과 한글이 짝으로 있음. (2) 같은 FMA·Uberon ID의 Wikidata 한글 이름과 일치. 영어 이름이 비슷하다는 이유로 잇지 않았다. 좌우는 이름에 좌우가 있을 때만 인정했고 좌우 규칙으로 만든 것은 `side_by_rule`로 표시했다.

근거 종류: EXTERNAL_REFERENCE_CONFIRMED 200, TEXTBOOK_CONFIRMED 79, TEXTBOOK_CONFIRMED+EXTERNAL_REFERENCE_CONFIRMED 71, LECTURE_CONFIRMED 38, TEXTBOOK_CONFIRMED+LECTURE_CONFIRMED+EXTERNAL_REFERENCE_CONFIRMED 31, LECTURE_CONFIRMED+EXTERNAL_REFERENCE_CONFIRMED 24, TEXTBOOK_CONFIRMED+LECTURE_CONFIRMED 20

교재 짝은 글자 인식(스캔)과 추출 본문에서 자동으로 찾았다. 그 가운데 쪽 글자를 직접 다시 본 것은 11곳이다(R.N4 p34, R.HK p103·185·202·203, R.F2 p31, R.AT p42·73·184, R.AS1 p145, R.U p65). 나머지는 자동 대조다. 대한해부학회·대한의사협회·KMLE·FIPAT 용어집은 재배포 제한 때문에 대조하지 않았다.

## 혈압·혈액순환에서 쓰는 구조 51개

39개는 교재·강의 짝 또는 같은 ID의 외부 이름으로 확인돼 있었다. 확인되지 않은 것: 허파엽 5개(자료에 낱말만 나옴), 부신정맥, 폐동맥줄기, 오른폐동맥, 교감신경줄기신경절, 그리고 프로젝트 이름만 있는 폐동맥·폐정맥·심실사이막(Registry 표시 이름 기준). 화면에서는 †를 붙인다.

## 화면 연결

- 공통 용어 데이터: `atlas-terms.json` + `registry-terms.json`(`js/anatomy/terminology.js`). Atlas와 학습 화면(Play)이 함께 쓴다.
- 학습 설정에 용어 고르기(교재·표준·임상·한영·영어)를 넣었고 Atlas와 같은 설정 값을 쓴다.
- 전신 DB 검색은 새로 확인된 한글 이름도 찾는다.
- 후보는 `term-review.html`(개발자용)에서만 보인다. 후보 파일은 Git·배포에 없다.
