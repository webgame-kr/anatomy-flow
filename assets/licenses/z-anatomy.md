# Z-Anatomy 파생 모델 (CC BY-SA 4.0) — `assets/anatomy/regulation/za-nerves-thyroid.glb`

**출처 표기**
> Z-Anatomy - The libre 3D atlas of anatomy - CC-BY-SA 4.0 (https://www.z-anatomy.com, https://github.com/Z-Anatomy)
> Z-Anatomy는 다음을 포함·참고한다: BodyParts3D - The Database Center for Life Science - CC-BY-SA 2.1 Japan,
> "Cranial Nerves and Foramina - by University of Dundee, CAHID - CC-BY 4.0"

- **라이선스:** [Creative Commons Attribution-ShareAlike 4.0 International](https://creativecommons.org/licenses/by-sa/4.0/)
  - 이 파일(파생물)도 **CC BY-SA 4.0**으로 배포한다. 이 저장소의 다른 파일(코드, BodyParts3D CC BY 4.0 모델, 직접 만든 모델)의 라이선스는 바뀌지 않는다. 서로 다른 라이선스 모델을 하나의 메시·GLB로 합치지 않았다(별도 파일, 장면에서 함께 표시만 한다).
- **원본:** `Z-Anatomy.zip` (86,734,957 bytes, sha256 `e029688545627bd0214b269e1063143abb580aad72b2c2445d6d8a9a0d9da736`) 안의 `Startup.blend`. 원본은 `raw-models/z-anatomy/`(Git 제외)에만 둔다.
- **쓴 객체 (7개):** `Thyroid gland`, `Vagus nerve (X).l`, `Vagus nerve (X).r`, `Sympathetic trunk.l`, `Sympathetic trunk.r`, `Ganglia of sympathetic trunk.l`, `Ganglia of sympathetic trunk.r`
- **쓰지 않은 것 (NC 조건):** Inner Ear(University of Dundee, CC BY-NC-SA 4.0), Kidney(Lissie Cowley, CC BY-NC 4.0). 콩팥은 BodyParts3D(CC BY 4.0) 모델을 쓴다.
- **미주신경 출처 메모:** Z-Anatomy Readme는 뇌신경 모델에 University of Dundee "Cranial Nerves and Foramina"(CC BY 4.0)를 참고·포함했다고 적는다. 미주신경 곡선이 그 자료에서 왔는지 객체 단위로 확인하지 못해, 위 출처 표기에 함께 적었다. CC BY 4.0은 CC BY-SA 4.0 파생물에 포함할 수 있다.

## 수정 내역 (변경 표시)
- `tools/blender/za_extract_regulation.py`로 만들었다. Blender를 `--disable-autoexec`(내장 스크립트 자동 실행 끔)로 열었다.
- 수정자(Mirror, Solidify, Subdivision)를 적용한 평가 메시를 썼다. 신경 곡선은 원본 굵기(bevel 0.5 mm)를 그대로 관 메시로 바꿨다.
- 위치: Z-Anatomy 좌표에서 T = (+0.0013, +0.0975, +0.0643) m(Blender Z-up)를 뺐다. STEP 04-B+에서 Z-Anatomy 심장과 BodyParts3D 심장을 비교해 잰 평행 이동이다. **Z-Anatomy 좌표가 BodyParts3D와 같다고 가정하지 않았다.**
  - 정렬 확인: 오른미주신경(옮긴 뒤)과 BodyParts3D 오른온목동맥 표면 사이 거리 중앙값 12.6 mm(9.4~15.8 mm, 목 부위 276점). 기하 근거일 뿐 해부학 검증이 아니다.
- glTF 내보내기에서 Z-up → Y-up을 한 번 바꿨다(다른 자산과 같은 장면 좌표).
- 교육용 재질 색(갑상샘 적갈색, 미주신경 노랑, 교감신경줄기·신경절 초록)을 새로 지정했다.

## 의학적 검증
전문가가 검증한 모델이 아니다. 신경의 굵기는 원본 표시값이며 실제 굵기가 아니다.

## STEP 05-A 추가 (2026-11-29): `assets/anatomy/respiratory/za-lung-lobes.glb`
- **쓴 객체 (5개):** `Superior lobe of right lung`, `Middle lobe of right lung`, `Inferior lobe of right lung`, `Superior lobe of left lung`, `Inferior lobe of left lung`
  - Readme의 출처 불명 "White matter" 계열, NC 조건 모델이 아니다. Z-Anatomy 출처 표기에 BodyParts3D(CC-BY-SA 2.1 Japan)가 모델 출처로 함께 적혀 있다.
- 이유: BodyParts3D의 폐엽 개념(FMA7333 등)에는 기관지 가지와 구역 혈관 element만 있고 폐 실질 표면이 없다.
- 수정 내역: `tools/blender/za_extract_lungs.py`(`--disable-autoexec`). Subdivision 수정자 적용, 같은 평행 이동 T를 빼서 BodyParts3D 원점에 맞춤, Z-up → Y-up, 교육용 재질 색.
  - 정렬 확인: BodyParts3D 기관지 가지 정점이 옮긴 폐엽 메시 안에 들어오는 비율 upper_lobe_of_right_lung 88.8% inside any lobe; lower_lobe_of_right_lung 94.5% inside any lobe; upper_lobe_of_left_lung 87.5% inside any lobe. 기하 근거일 뿐 해부학 검증이 아니다.
- 이 파일도 **CC BY-SA 4.0**이며 별도 파일이다(BodyParts3D CC BY 4.0 모델과 합치지 않음).

## STEP 05-B 추가 (2026-11-29): 전신 모델 라이브러리 `assets/anatomy/library/za/za-*.glb` (9개)
- **패키지:** 말초신경·신경얼기·뇌신경, 림프절·편도, 눈물기관·고막·귓바퀴·귀관, 가슴막·그물막·창자간막·귀밑샘·인두 점막·뇌하수체 엽·갑상샘·손발톱, 경막·대뇌낫·소뇌천막, 근육·근막·윤활주머니 보완, 관절주머니·인대·관절원판 보완, 꼬리뼈·갈비연골 보완, 구불결장·물렁입천장·목젖.
  - 사양: `tools/asset-processing/specs/za-library.json`
  - 보완 선택 근거: `tools/anatomy/za_supplement.py`
- **고른 방법:**
  - BodyParts3D에 같은 이름이 없을 것.
  - 같은 조직 종류의 BodyParts3D 표면과 겹치는 비율이 0.5 미만일 것(형상 기준).
  - 뼈·내장은 허용 목록만 고른다.
- **제외 (라이선스):**
  - 속귀(Anatomy of the Inner Ear, Dundee, CC-BY-NC-SA 4.0)
  - 콩팥·콩팥깔때기(Lissie Cowley, CC-BY-NC 4.0)
  - 'White matter'·Brainder 계열(출처 불명)
  - 귓속뼈(속귀 모델과 같은 출처일 수 있어 확인 전까지)
- **수정 내역:**
  - 수정자 적용, 평행 이동 −T로 BodyParts3D 원점에 맞춤, Z-up → Y-up, 교육용 재질 색, Draco 압축.
  - 신경 곡선(Curve)은 원본 굵기(bevel)로 관 메시를 만들었다. 웹용으로 관 분할을 줄였다(둘레 12→6면, 구간 12→4). 경로 제어점과 굵기는 그대로다.
- **표시:** 림프절은 Z-Anatomy가 위치를 나타내려고 둔 단순한 둥근 형상이다. 실제 림프절의 모양이나 개수가 아니다.
- **정렬 거리 검사:** 정중신경↔위팔동맥 4.6 mm, 넙다리신경↔넙다리동맥 15.3 mm, 미주신경↔온목동맥 12.6 mm(중앙값). 기하 근거일 뿐 해부학 검증이 아니다.
- 모두 **CC BY-SA 4.0**이며, BodyParts3D(CC BY 4.0) 패키지와 합치지 않은 별도 파일이다.

## STEP 05-F 수정 내역 (2026-11-30)
- 대상: `assets/anatomy/library/za/*.glb`, `assets/anatomy/regulation/za-nerves-thyroid.glb`
- 내용: 좌우 대칭 복사(음수 배율) 객체의 뒤집힌 면 방향을 바로잡음(184개 노드). 정점 위치·노드 이름·경계 상자는 그대로. 라이선스는 CC BY-SA 4.0 그대로다.
