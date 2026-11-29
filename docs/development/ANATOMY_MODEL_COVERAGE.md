# 전신 해부학 모델 확보 현황 (STEP 05-B)

생성: `tools/anatomy/library_coverage.py` (2026-11-29). 수치는 실제 파일·데이터에서 센 값이다. 의학적 검토 전.

- 파일 수 ≠ 구조 수: GLB 하나에 노드(구조) 여러 개가 들어 있다.
- 기준 목록 일치는 이름 검사(정규식)이며 해부학 검증이 아니다.
- 100%는 그 기준 목록 안의 비율이다. 인체 전체 완성을 뜻하지 않는다.

## 1. 요약

| 항목 | 값 |
|---|---|
| Registry 해부학 개념 | 17,419 |
| 원본 모델 확인 개념 | 3,747 |
| 원본 다운로드 개념 | 3,733 |
| GLB 변환 개념(Registry) | 2,199 |
| 엔진 연결 개념(Registry INTEGRATED) | 2,199 |
|   └ 그중 element 포함으로 센 것 | 394 |
| Atlas 모델 구조(선택 단위) | 2,221 |
|   └ Registry 개념과 연결 | 1,863 |
|   └ Registry 밖(Z-Anatomy 객체, 매핑 검토) | 358 |
| Atlas 상위 구조(Registry 관계로 묶음) | 719 |
| 독립 선택 가능 구조 | 2,221 |
| 전신 좌표에 통합된 구조 | 2,221 |
| 독립 장면에서만 쓰는 구조 | 0 |
| 모델 없는 개념(Registry MISSING) | 11,796 |
| 개념 모델 구조 | 3 |
| 라이선스 개별 확인 대기 | 187 |
| 전문가 검토 완료 | 0 |
| 라이브러리 GLB 파일 | 74 |
| 라이브러리 노드 | 3,072 |
| 배포 GLB 전체(기존 포함) | 102 |
| 라이브러리 삼각형 | 7,807,030 |
| 라이브러리 파일 크기(byte) | 30,677,580 |
| 복합 대체 표면(기본 숨김) | 8 |
| 덮는 막(기본 숨김) | 79 |

## 2. 레이어(계통)별 모델

| 레이어 | 계통 | 모델 구조 | 노드 | 삼각형 | 파일 | 크기(MB) | 기본 표시 | 출처 |
|---|---|---|---|---|---|---|---|---|
| 피부 | integumentary | 6 | 8 | 233,222 | 2 | 0.69 | 예 | BodyParts3D 4.0, Z-Anatomy |
| 골격계 | skeletal | 262 | 267 | 586,716 | 7 | 2.25 | 예 | BodyParts3D 4.0, Z-Anatomy |
| 관절·연골·인대 | skeletal | 144 | 184 | 194,321 | 7 | 1.05 | 아니오 | BodyParts3D 4.0, Z-Anatomy |
| 근육계 | muscular | 563 | 685 | 3,029,559 | 17 | 12.46 | 아니오 | BodyParts3D 4.0, Z-Anatomy |
| 뇌·척수 | nervous | 118 | 140 | 637,179 | 5 | 2.26 | 예 | BodyParts3D 4.0, Z-Anatomy |
| 말초신경·감각기관 | nervous | 232 | 335 | 528,612 | 3 | 1.65 | 아니오 | BodyParts3D 4.0, Z-Anatomy |
| 심장 | cardiovascular | 23 | 23 | 108,510 | 1 | 0.39 | 예 | BodyParts3D 4.0 |
| 혈관 | cardiovascular | 636 | 1024 | 1,915,050 | 15 | 6.73 | 아니오 | BodyParts3D 4.0 |
| 호흡기계 | respiratory | 122 | 315 | 452,105 | 5 | 1.29 | 예 | BodyParts3D 4.0, Z-Anatomy |
| 소화기계 | digestive | 147 | 204 | 636,003 | 6 | 1.39 | 예 | BodyParts3D 4.0, Z-Anatomy |
| 비뇨기계 | urinary | 13 | 14 | 12,922 | 1 | 0.04 | 예 | BodyParts3D 4.0 |
| 내분비계 | endocrine | 59 | 67 | 200,391 | 2 | 0.09 | 예 | BodyParts3D 4.0, Z-Anatomy |
| 림프·면역계 (지라·가슴샘·편도) | lymphatic_immune | 5 | 5 | 3,746 | 2 | 0.45 | 예 | BodyParts3D 4.0, Z-Anatomy |
| 림프절 (Z-Anatomy 위치 표시 형상) | lymphatic_immune | 108 | 153 | 109,032 | 1 | 0.45 | 아니오 | Z-Anatomy |
| 생식계 (남성 모델) | reproductive | 20 | 22 | 35,986 | 1 | 0.04 | 아니오 | BodyParts3D 4.0 |
| 대체 표면 (겹침, 기본 숨김) | - | 8 | 9 | 16,740 | 3 | 0.08 | 아니오 | BodyParts3D 4.0 |

## 3. 기준 목록(요구서 8장) 확보율

| 계통 | 항목 | 있음 | 일부 | 없음 | 있음 비율 |
|---|---|---|---|---|---|
| 골격계 | 29 | 28 | 0 | 1 | 96.6% |
| 근육계 | 17 | 16 | 0 | 1 | 94.1% |
| 신경계·감각기관 | 28 | 22 | 1 | 5 | 78.6% |
| 심혈관계 | 24 | 20 | 0 | 4 | 83.3% |
| 호흡기계 | 18 | 14 | 0 | 4 | 77.8% |
| 소화기계 | 26 | 26 | 0 | 0 | 100.0% |
| 비뇨기계 | 12 | 6 | 0 | 6 | 50.0% |
| 내분비계 | 9 | 7 | 0 | 2 | 77.8% |
| 림프·면역계 | 14 | 9 | 0 | 5 | 64.3% |
| 외피계 | 8 | 4 | 0 | 4 | 50.0% |
| 생식계 | 15 | 6 | 0 | 9 | 40.0% |

### 골격계

| 구조 | 상태 | 일치 수 | 예 | 출처 |
|---|---|---|---|---|
| 머리뼈 구성 뼈 | 있음 | 14/5 | ethmoid bone, left anterior ethmoidal nerve, left parietal bone, left posterior ethmoidal nerve | BodyParts3D 4.0 |
| 얼굴뼈 | 있음 | 17/5 | Meningeal branch of maxillary nerve, left inferior nasal concha, left lacrimal bone, left maxillary nerve | BodyParts3D 4.0, Z-Anatomy |
| 목뼈 | 있음 | 13/5 | intervertebral disk of axis, intervertebral disk of fifth cervical vertebra, intervertebral disk of fourth cervical vertebra, intervertebral disk of seventh cervical vertebra | BodyParts3D 4.0 |
| 등뼈 | 있음 | 23/10 | intervertebral disk of eighth thoracic vertebra, intervertebral disk of eleventh thoracic vertebra, intervertebral disk of fifth thoracic vertebra, intervertebral disk of first thoracic vertebra | BodyParts3D 4.0 |
| 허리뼈 | 있음 | 10/5 | intervertebral disk of fifth lumbar vertebra, intervertebral disk of first lumbar vertebra, intervertebral disk of fourth lumbar vertebra, intervertebral disk of second lumbar vertebra | BodyParts3D 4.0 |
| 엉치뼈 | 있음 | 1/1 | 엉치뼈 | BodyParts3D 4.0 |
| 꼬리뼈 | 있음 | 1/1 | 꼬리뼈 | Z-Anatomy |
| 갈비뼈 | 있음 | 29/20 | Costal cartilage of eighth rib, Costal cartilage of first rib, Costal cartilage of ninth rib, Costal cartilage of tenth rib | BodyParts3D 4.0, Z-Anatomy |
| 복장뼈 | 있음 | 3/1 | body of sternum, manubrium of sternum, xiphoid process | BodyParts3D 4.0 |
| 빗장뼈 | 있음 | 2/2 | left clavicle, right clavicle | BodyParts3D 4.0 |
| 어깨뼈 | 있음 | 25/2 | Dorsal scapular nerve, Inferior subscapular nerve, Scapular spinal part of deltoid muscle, Superior subscapular nerve | BodyParts3D 4.0, Z-Anatomy |
| 위팔뼈 | 있음 | 2/2 | 오른위팔뼈, 왼위팔뼈 | BodyParts3D 4.0 |
| 노뼈 | 있음 | 2/2 | left radius, right radius | BodyParts3D 4.0 |
| 자뼈 | 있음 | 2/2 | 오른자뼈, 왼자뼈 | BodyParts3D 4.0 |
| 손목뼈 | 있음 | 16/12 | left capitate, left hamate, left lunate, left pisiform | BodyParts3D 4.0 |
| 손허리뼈 | 있음 | 10/8 | left fifth metacarpal bone, left first metacarpal bone, left fourth metacarpal bone, left second metacarpal bone | BodyParts3D 4.0 |
| 손가락뼈 | 있음 | 28/20 | distal phalanx of left index finger, distal phalanx of left little finger, distal phalanx of left middle finger, distal phalanx of left ring finger | BodyParts3D 4.0 |
| 골반뼈 | 있음 | 2/2 | left hip bone, right hip bone | BodyParts3D 4.0 |
| 넙다리뼈 | 있음 | 3/2 | Ligament of head of femur, 오른넙다리뼈, 왼넙다리뼈 | BodyParts3D 4.0, Z-Anatomy |
| 무릎뼈 | 있음 | 10/2 | Deep infrapatellar bursa, Infrapatellar branch of saphenous nerve, Subcutaneous prepatellar bursa, Subfacial prepatellar bursa | BodyParts3D 4.0, Z-Anatomy |
| 정강뼈 | 있음 | 3/2 | Subcutaneous bursa of tuberosity of tibia, 오른정강뼈, 왼정강뼈 | BodyParts3D 4.0, Z-Anatomy |
| 종아리뼈 | 있음 | 2/2 | 오른종아리뼈, 왼종아리뼈 | BodyParts3D 4.0 |
| 발목뼈 | 있음 | 14/10 | left calcaneus, left cuboid bone, left intermediate cuneiform bone, left lateral cuneiform bone | BodyParts3D 4.0 |
| 발허리뼈 | 있음 | 10/8 | left fifth metatarsal bone, left first metatarsal bone, left fourth metatarsal bone, left second metatarsal bone | BodyParts3D 4.0 |
| 발가락뼈 | 있음 | 28/20 | distal phalanx of left big toe, distal phalanx of left fourth toe, distal phalanx of left little toe, distal phalanx of left second toe | BodyParts3D 4.0 |
| 관절연골 | 없음 | 0/1 |  |  |
| 인대 | 있음 | 54/10 | Anterior sacro-iliac ligament, Collateral interphalangeal ligaments of foot, Collateral interphalangeal ligaments of hand, Collateral metacarpophalangeal ligaments | BodyParts3D 4.0, Z-Anatomy |
| 추간판 | 있음 | 38/5 | Intervertebral disc C2-C3, Intervertebral disc C3-C4, Intervertebral disc C4-C5, Intervertebral disc C6-C7 | BodyParts3D 4.0, Z-Anatomy |
| 갈비연골 | 있음 | 18/5 | Costal cartilage of eighth rib, Costal cartilage of first rib, Costal cartilage of ninth rib, Costal cartilage of tenth rib | BodyParts3D 4.0, Z-Anatomy |

### 근육계

| 구조 | 상태 | 일치 수 | 예 | 출처 |
|---|---|---|---|---|
| 얼굴 근육 | 있음 | 25/5 | Depressor anguli oris, Orbital part of orbicularis oculi, Palpebral part of orbicularis oculi, Procerus muscle | BodyParts3D 4.0, Z-Anatomy |
| 씹기근육 | 있음 | 11/4 | Inferior head of lateral pterygoid muscle, Masseteric fascia, Superior head of lateral pterygoid muscle, left deep part of masseter muscle | Z-Anatomy |
| 목 근육 | 있음 | 38/8 | Nerve to mylohyoid muscle, hyoid bone, inferior oblique part of left longus colli, left digastric | BodyParts3D 4.0, Z-Anatomy |
| 가슴 근육 | 있음 | 31/4 | Clavicular head of pectoralis major muscle, External intercostal membrane, Intercostal nerves, Intercostal nodes | BodyParts3D 4.0, Z-Anatomy |
| 등 근육 | 있음 | 40/8 | ascending part of left trapezius, ascending part of right trapezius, descending part of left trapezius, descending part of right trapezius | BodyParts3D 4.0, Z-Anatomy |
| 배 근육 | 있음 | 9/4 | Quadratus lumborum muscle, left external oblique, left pyramidalis, left transversus abdominis muscle | BodyParts3D 4.0, Z-Anatomy |
| 어깨 근육 | 있음 | 27/6 | Deltoid fascia, Scapular spinal part of deltoid muscle, Subdeltoid bursa, Subtendinous bursa of infraspinatus muscle | BodyParts3D 4.0, Z-Anatomy |
| 위팔 근육 | 있음 | 15/4 | Subtendinous bursa of triceps brachii muscle, lateral head of left triceps brachii, lateral head of right triceps brachii, left brachialis | BodyParts3D 4.0, Z-Anatomy |
| 아래팔 근육 | 있음 | 42/10 | Humeral head of extensor carpi ulnaris, Tendon of extensor digitorum longus, Tendon sheath of extensor digitorum and extensor indicis, Tendon sheath of flexor digitorum longus | BodyParts3D 4.0, Z-Anatomy |
| 손 근육 | 있음 | 54/6 | Anterior interosseous nerve of forearm, Dorsal interossei muscles of foot, Dorsal interossei muscles of hand, Plantar interossei muscles | BodyParts3D 4.0, Z-Anatomy |
| 골반 근육 | 있음 | 49/6 | Anterior branch of obturator nerve, Bursa of piriformis muscle, Iliopsoas fascia, Nerve to piriformis muscle | BodyParts3D 4.0, Z-Anatomy |
| 넓적다리 근육 | 있음 | 44/10 | Inferior subtendinous bursa of biceps femoris muscle, Semimembranosus bursa, Subtendinous bursa of sartorius muscle, Superior bursa of biceps femoris muscle | BodyParts3D 4.0, Z-Anatomy |
| 종아리 근육 | 있음 | 36/8 | Common tendon sheath of fibularis muscles, Medial subtendinous bursa of gastrocnemius muscle, Plantar tendon sheath of fibularis longus muscle, Subtendinous bursa of tibialis anterior | BodyParts3D 4.0, Z-Anatomy |
| 발 근육 | 있음 | 18/4 | Dorsal interossei muscles of foot, Dorsal interossei muscles of hand, Plantar interossei muscles, Quadratus plantae muscle | BodyParts3D 4.0, Z-Anatomy |
| 주요 힘줄 | 있음 | 21/4 | Common tendon sheath of fibularis muscles, Palmar aponeurosis, Plantar tendon sheath of fibularis longus muscle, Tendon of extensor digitorum longus | BodyParts3D 4.0, Z-Anatomy |
| 근막 | 있음 | 29/2 | Antebrachial fascia, Anterior layer of thoracolumbar fascia, Brachial fascia, Crural fascia | BodyParts3D 4.0, Z-Anatomy |
| 표층·심층 구분 | 없음 | 0/1 |  |  |

### 신경계·감각기관

| 구조 | 상태 | 일치 수 | 예 | 출처 |
|---|---|---|---|---|
| 대뇌반구 | 있음 | 37/2 | anterior part of left superior temporal gyrus, anterior part of right superior temporal gyrus, branch of left middle cerebral artery to left angular gyrus, branch of right middle cerebral artery to right angular gyrus | BodyParts3D 4.0 |
| 대뇌엽 | 일부 | 4/8 | left insula, left occipital lobe, right insula, right occipital lobe | BodyParts3D 4.0 |
| 뇌실 | 있음 | 14/3 | anterior papillary muscle of right ventricle, anterolateral head of lateral papillary muscle of left ventricle, fourth ventricle, heart ventricle wall | BodyParts3D 4.0 |
| 뇌량 | 있음 | 1/1 | corpus callosum | BodyParts3D 4.0 |
| 시상 | 있음 | 5/1 | left stria medullaris of thalamus, right stria medullaris of thalamus, 시상하부, 오른시상 | BodyParts3D 4.0 |
| 시상하부 | 있음 | 1/1 | 시상하부 | BodyParts3D 4.0 |
| 중간뇌 | 있음 | 3/1 | cerebral peduncle, midbrain cerebral aqueduct, 중간뇌 | BodyParts3D 4.0 |
| 다리뇌 | 있음 | 1/1 | 다리뇌 | BodyParts3D 4.0 |
| 숨뇌 | 있음 | 1/1 | 숨뇌 | BodyParts3D 4.0 |
| 소뇌 | 있음 | 15/1 | anterior inferior cerebellar artery, lateral branch of left superior cerebellar artery, lateral branch of right superior cerebellar artery, left posterior inferior cerebellar artery | BodyParts3D 4.0, Z-Anatomy |
| 척수 | 없음 | 0/1 |  |  |
| 척수신경 | 있음 | 5/4 | Anterior root of spinal nerve, Intercostal nerves, Long thoracic nerve, left dorsal root of spinal cord | Z-Anatomy |
| 뇌신경 12쌍 | 있음 | 41/10 | Supratrochlear nodes, cochlear nerve, inferior branch of left oculomotor nerve, inferior branch of right oculomotor nerve | BodyParts3D 4.0, Z-Anatomy |
| 신경얼기 | 있음 | 12/4 | Anterior division of inferior trunk of brachial plexus, Anterior division of middle trunk of brachial plexus, Anterior division of superior trunk of brachial plexus, Inferior trunk of brachial plexus | BodyParts3D 4.0, Z-Anatomy |
| 주요 말초신경 | 있음 | 57/8 | (Communicating branch of median nerve with ulnar nerve), Anterior branch of obturator nerve, Anterior cutaneous branches of femoral nerve, Common palmar digital branches of median nerve | Z-Anatomy |
| 교감신경계 | 있음 | 4/2 | Ganglia of sympathetic trunk, Sympathetic nerves, 오른교감신경줄기, 왼교감신경줄기 | Z-Anatomy |
| 부교감신경계 | 있음 | 2/1 | 오른미주신경, 왼미주신경 | Z-Anatomy |
| 신경절 | 있음 | 5/2 | Ganglia of sympathetic trunk, communicating branch of left nasociliary nerve with left ciliary ganglion, communicating branch of right nasociliary nerve with right ciliary ganglion, left ciliary ganglion | BodyParts3D 4.0, Z-Anatomy |
| 안구 | 있음 | 7/2 | Suspensory ligament of eyeball, anterior chamber of left eyeball, anterior chamber of right eyeball, left sclera | BodyParts3D 4.0, Z-Anatomy |
| 각막 | 있음 | 2/2 | left cornea, right cornea | BodyParts3D 4.0 |
| 수정체 | 있음 | 4/2 | left lens, right lens, suspensory ligament of left lens, suspensory ligament of right lens | BodyParts3D 4.0 |
| 망막 | 있음 | 10/2 | Extensor retinaculum of wrist, Flexor retinaculum of ankle, Inferior extensor retinaculum of ankle, Inferior fibular retinaculum | BodyParts3D 4.0, Z-Anatomy |
| 시신경 | 있음 | 2/1 | left optic nerve, right optic nerve | BodyParts3D 4.0, Z-Anatomy |
| 외이 | 있음 | 2/2 | 오른고막, 왼고막 | Z-Anatomy |
| 중이 | 없음 | 0/1 |  |  |
| 내이 | 없음 | 0/1 |  |  |
| 달팽이관 | 없음 | 0/1 |  |  |
| 반고리관 | 없음 | 0/1 |  |  |

### 심혈관계

| 구조 | 상태 | 일치 수 | 예 | 출처 |
|---|---|---|---|---|
| 심장 외부 | 있음 | 5/3 | anterior cardiac vein, great vein of heart, heart ventricle wall, middle cardiac vein | BodyParts3D 4.0 |
| 심장벽 | 있음 | 3/1 | heart ventricle wall, 우심방벽, 좌심방벽 | BodyParts3D 4.0 |
| 심방 | 있음 | 4/2 | 우심방 내강, 우심방벽, 좌심방 내강, 좌심방벽 | BodyParts3D 4.0 |
| 심실 | 있음 | 13/2 | anterior papillary muscle of right ventricle, anterolateral head of lateral papillary muscle of left ventricle, fourth ventricle, heart ventricle wall | BodyParts3D 4.0 |
| 심실중격 | 없음 | 0/1 |  |  |
| 심장판막 | 있음 | 11/4 | anterior cusp of aortic valve, anterior leaflet of mitral valve, anterior leaflet of tricuspid valve, left anterior cusp of pulmonary valve | BodyParts3D 4.0 |
| 유두근 | 있음 | 5/2 | anterior papillary muscle of right ventricle, anterolateral head of lateral papillary muscle of left ventricle, lateral papillary muscle of left ventricle, posterior papillary muscle of right ventricle | BodyParts3D 4.0 |
| 힘줄끈 | 없음 | 0/1 |  |  |
| 심장 전도계 | 없음 | 0/1 |  |  |
| 관상동맥 | 있음 | 31/2 | circumflex branch of left coronary artery, conus branch of anterior interventricular branch of left coronary artery, descending branch of left lateral circumflex femoral artery, descending branch of right lateral circumflex femoral artery | BodyParts3D 4.0 |
| 관상정맥 | 있음 | 5/2 | anterior cardiac vein, coronary sinus, great vein of heart, middle cardiac vein | BodyParts3D 4.0 |
| 대동맥 | 있음 | 7/2 | abdominal aorta, ascending aorta, bronchial branch of arch of aorta, descending aorta | BodyParts3D 4.0 |
| 전신 주요 동맥 | 있음 | 69/15 | Subclavian nerve, anterior division of left renal artery, anterior division of right renal artery, celiac artery | BodyParts3D 4.0, Z-Anatomy |
| 전신 주요 정맥 | 있음 | 38/10 | Infrapatellar branch of saphenous nerve, Medial crural cutaneous branches of saphenous nerve, Node of arch of azygos vein, accessory hemiazygos vein | BodyParts3D 4.0, Z-Anatomy |
| 상대정맥 | 있음 | 1/1 | 위대정맥 | BodyParts3D 4.0 |
| 하대정맥 | 있음 | 1/1 | 아래대정맥 | BodyParts3D 4.0 |
| 폐동맥 | 있음 | 3/2 | 우폐동맥, 좌폐동맥, 폐동맥줄기 | BodyParts3D 4.0 |
| 폐정맥 | 있음 | 4/2 | 우상폐정맥, 우하폐정맥, 좌상폐정맥, 좌하폐정맥 | BodyParts3D 4.0 |
| 간문맥 | 있음 | 18/1 | anterior inferior segmental branch of right portal vein, anterior superior segmental branch of right portal vein, caudate lobe branch of left portal vein, caudate lobe branch of right portal vein | BodyParts3D 4.0 |
| 신장 혈관 | 있음 | 24/2 | anterior division of left renal artery, anterior division of right renal artery, inferior segmental branch of left renal artery, inferior segmental branch of right renal artery | BodyParts3D 4.0 |
| 뇌혈관 | 있음 | 43/6 | anterior communicating artery, anterior inferior cerebellar artery, anterolateral central branch of left middle cerebral artery, anterolateral central branch of right middle cerebral artery | BodyParts3D 4.0 |
| 상지 혈관 | 있음 | 56/6 | Antebrachial fascia, Anterior branch of medial antebrachial cutaneous nerve, Anterior division of inferior trunk of brachial plexus, Anterior division of middle trunk of brachial plexus | BodyParts3D 4.0, Z-Anatomy |
| 하지 혈관 | 있음 | 110/6 | (Anterior tibial node), (Posterior tibial node), Anterior cutaneous branches of femoral nerve, Anterior root of posterior femoral cutaneous nerve | BodyParts3D 4.0, Z-Anatomy |
| 미세혈관 | 없음 | 0/1 |  |  |

### 호흡기계

| 구조 | 상태 | 일치 수 | 예 | 출처 |
|---|---|---|---|---|
| 코 | 있음 | 5/1 | cartilage of nasal septum, left lateral nasal cartilage, left major alar cartilage, right lateral nasal cartilage | BodyParts3D 4.0 |
| 비강 | 있음 | 4/1 | Mucosa of nasal cavity, cartilage of nasal septum, left inferior nasal concha, right inferior nasal concha | BodyParts3D 4.0, Z-Anatomy |
| 코곁굴 | 있음 | 4/1 | left anterior ethmoidal nerve, left posterior ethmoidal nerve, right anterior ethmoidal nerve, right posterior ethmoidal nerve | BodyParts3D 4.0 |
| 인두 | 있음 | 13/1 | Retropharyngeal nodes, hypopharynx, left inferior pharyngeal constrictor, left middle pharyngeal constrictor | BodyParts3D 4.0, Z-Anatomy |
| 후두 | 있음 | 13/2 | cricoid cartilage, left arytenoid cartilage, left lateral crico-arytenoid, left oblique arytenoid | BodyParts3D 4.0 |
| 후두덮개 | 있음 | 5/1 | epiglottis, hyoepiglottic ligament, left aryepiglotticus, right aryepiglotticus | BodyParts3D 4.0 |
| 기관 | 있음 | 4/1 | Paratracheal cervical nodes, Paratracheal thoracic nodes, Pretracheal nodes, 기관 | BodyParts3D 4.0, Z-Anatomy |
| 기관연골 | 없음 | 0/1 |  |  |
| 주기관지 | 있음 | 2/2 | right main bronchus proper, 왼주기관지 | BodyParts3D 4.0 |
| 엽기관지 | 없음 | 0/2 |  |  |
| 구역기관지 | 있음 | 18/8 | lateral segmental bronchial tree, left anterior basal segmental bronchial tree, left anterior segmental bronchial tree, left apical segmental bronchial tree | BodyParts3D 4.0 |
| 좌폐·우폐 | 있음 | 5/5 | 오른허파 아래엽, 오른허파 위엽, 오른허파 중간엽, 왼허파 아래엽 | Z-Anatomy |
| 폐엽 | 있음 | 5/5 | 오른허파 아래엽, 오른허파 위엽, 오른허파 중간엽, 왼허파 아래엽 | Z-Anatomy |
| 폐열 | 없음 | 0/1 |  |  |
| 기관지폐구역 | 없음 | 0/1 |  |  |
| 흉막 | 있음 | 1/1 | 가슴막 | Z-Anatomy |
| 횡격막 | 있음 | 3/1 | Inferior diaphragmatic nodes, Superior diaphragmatic nodes, 가로막 | BodyParts3D 4.0, Z-Anatomy |
| 호흡 관련 근육 | 있음 | 27/3 | External intercostal membrane, Intercostal nerves, Intercostal nodes, Internal intercostal membrane | BodyParts3D 4.0, Z-Anatomy |

### 소화기계

| 구조 | 상태 | 일치 수 | 예 | 출처 |
|---|---|---|---|---|
| 구강 | 있음 | 5/1 | gingiva of lower jaw, gingiva of upper jaw, lip, palatine uvula | BodyParts3D 4.0, Z-Anatomy |
| 치아 | 있음 | 28/20 | left lower central secondary incisor tooth, left lower first secondary molar tooth, left lower first secondary premolar tooth, left lower lateral secondary incisor tooth | BodyParts3D 4.0 |
| 혀 | 있음 | 1/1 | 혀 | BodyParts3D 4.0 |
| 침샘 | 있음 | 8/3 | Intraglandular parotid nodes, Superficial parotid nodes, left sublingual gland, left submandibular gland | BodyParts3D 4.0, Z-Anatomy |
| 인두 | 있음 | 3/1 | hypopharynx, nasopharynx, oropharynx | Z-Anatomy |
| 식도 | 있음 | 4/1 | Juxta-oesophageal nodes, esophageal artery, set of oesophageal branches of thoracic aorta, 식도 | BodyParts3D 4.0, Z-Anatomy |
| 위 | 있음 | 1/1 | 위 | BodyParts3D 4.0 |
| 위의 세부 영역 | 있음 | 11/1 | (Retropyloric nodes), (Subpyloric nodes), Lateral pericardial nodes, Prepericardial nodes | BodyParts3D 4.0, Z-Anatomy |
| 십이지장 | 있음 | 9/1 | Superior pancreaticoduodenal nodes, anterior inferior pancreaticoduodenal artery, anterior superior pancreaticoduodenal artery, inferior pancreaticoduodenal artery | BodyParts3D 4.0, Z-Anatomy |
| 공장 | 있음 | 3/1 | distal part of jejunum, middle part of jejunum, proximal part of jejunum | BodyParts3D 4.0 |
| 회장 | 있음 | 3/1 | distal part of ileum, middle part of ileum, proximal part of ileum | BodyParts3D 4.0 |
| 맹장 | 있음 | 1/1 | ileocecal junction | BodyParts3D 4.0 |
| 충수 | 있음 | 2/1 | mesoappendix, 막창자꼬리 | BodyParts3D 4.0, Z-Anatomy |
| 오름결장 | 있음 | 1/1 | 오름잘록창자 | BodyParts3D 4.0 |
| 가로결장 | 있음 | 1/1 | 가로잘록창자 | BodyParts3D 4.0 |
| 내림결장 | 있음 | 1/1 | 내림잘록창자 | BodyParts3D 4.0 |
| 구불결장 | 있음 | 1/1 | 구불잘록창자 | Z-Anatomy |
| 직장 | 있음 | 1/1 | 곧창자 | BodyParts3D 4.0 |
| 항문 | 있음 | 1/1 | external anal sphincter | BodyParts3D 4.0 |
| 간 | 있음 | 10/4 | caudate lobe of liver, hepatovenous segment ii, hepatovenous segment iii, hepatovenous segment iv | BodyParts3D 4.0 |
| 담낭 | 있음 | 1/1 | 쓸개 | BodyParts3D 4.0 |
| 담관 | 있음 | 13/2 | anterior inferior tributary of right hepatic biliary tree, anterior superior tributary of right hepatic biliary tree, caudate lobe tributary of left hepatic biliary tree, common hepatic duct | BodyParts3D 4.0 |
| 췌장 | 있음 | 17/1 | Inferior pancreatic nodes, Superior pancreatic nodes, Superior pancreaticoduodenal nodes, anterior inferior pancreaticoduodenal artery | BodyParts3D 4.0, Z-Anatomy |
| 췌관 | 있음 | 2/1 | pancreatic duct, pancreatic duct tree | BodyParts3D 4.0 |
| 장간막 | 있음 | 3/1 | mesentery of colon, mesentery of small intestine, transverse mesocolon | BodyParts3D 4.0, Z-Anatomy |
| 복막 관련 구조 | 있음 | 2/1 | greater omentum, lesser omentum | Z-Anatomy |

### 비뇨기계

| 구조 | 상태 | 일치 수 | 예 | 출처 |
|---|---|---|---|---|
| 좌우 신장 | 있음 | 2/2 | 오른콩팥, 왼콩팥 | BodyParts3D 4.0 |
| 신피질 | 없음 | 0/1 |  |  |
| 신수질 | 없음 | 0/1 |  |  |
| 신장피라미드 | 없음 | 0/1 |  |  |
| 신배 | 없음 | 0/1 |  |  |
| 신우 | 없음 | 0/1 |  |  |
| 신장동맥 | 있음 | 20/2 | anterior division of left renal artery, anterior division of right renal artery, inferior segmental branch of left renal artery, inferior segmental branch of right renal artery | BodyParts3D 4.0 |
| 신장정맥 | 있음 | 4/2 | left suprarenal vein, right suprarenal vein, 오른콩팥정맥, 왼콩팥정맥 | BodyParts3D 4.0 |
| 좌우 요관 | 있음 | 4/2 | ureteric segment of left renal artery, ureteric segment of right renal artery, 오른요관, 왼요관 | BodyParts3D 4.0 |
| 방광 | 있음 | 2/1 | 방광, 쓸개 | BodyParts3D 4.0 |
| 요도 | 있음 | 1/1 | 요도 | BodyParts3D 4.0 |
| 관련 조임근 | 없음 | 0/1 |  |  |

### 내분비계

| 구조 | 상태 | 일치 수 | 예 | 출처 |
|---|---|---|---|---|
| 시상하부 | 있음 | 1/1 | 시상하부 | BodyParts3D 4.0 |
| 뇌하수체 | 있음 | 3/1 | 뇌하수체, 뇌하수체 뒤엽, 뇌하수체 앞엽 | BodyParts3D 4.0, Z-Anatomy |
| 송과샘 | 있음 | 1/1 | 솔방울샘 | BodyParts3D 4.0 |
| 갑상샘 | 있음 | 1/1 | 갑상샘 | Z-Anatomy |
| 부갑상샘 | 없음 | 0/1 |  |  |
| 좌우 부신 | 있음 | 2/2 | 오른부신, 왼부신 | BodyParts3D 4.0 |
| 췌장 | 있음 | 17/1 | Inferior pancreatic nodes, Superior pancreatic nodes, Superior pancreaticoduodenal nodes, anterior inferior pancreaticoduodenal artery | BodyParts3D 4.0, Z-Anatomy |
| 난소 | 없음 | 0/1 |  |  |
| 고환 | 있음 | 2/2 | 오른고환, 왼고환 | BodyParts3D 4.0 |

### 림프·면역계

| 구조 | 상태 | 일치 수 | 예 | 출처 |
|---|---|---|---|---|
| 대표 림프관 | 없음 | 0/1 |  |  |
| 림프줄기 | 없음 | 0/1 |  |  |
| 림프절 | 있음 | 108/20 | (Anterior tibial node), (Lateral lacunar node), (Posterior tibial node), (Retropyloric nodes) | Z-Anatomy |
| 목 림프절 | 있음 | 12/2 | Anterior inferior jugular nodes, Inferior deep lateral cervical nodes, Intraglandular parotid nodes, Lateral superior jugular node | Z-Anatomy |
| 겨드랑 림프절 | 있음 | 5/2 | Anterior axillary nodes, Apical axillary nodes, Central axillary nodes, Lateral axillary nodes | Z-Anatomy |
| 가슴 림프절 | 있음 | 6/2 | Inferior tracheobronchial nodes, Intercostal nodes, Lateral pericardial nodes, Parasternal nodes | Z-Anatomy |
| 복부 림프절 | 있음 | 23/3 | Central superior mesenteric nodes, Coeliac nodes, Ileocolic nodes, Inferior pancreatic nodes | Z-Anatomy |
| 샅 림프절 | 있음 | 7/2 | Inferior superficial inguinal nodes, Superolateral superficial inguinal nodes, Superomedial superficial inguinal nodes, left intermediate deep inguinal lymph node | Z-Anatomy |
| 가슴림프관 | 없음 | 0/1 |  |  |
| 오른림프관 | 없음 | 0/1 |  |  |
| 비장 | 있음 | 1/1 | 지라 | BodyParts3D 4.0 |
| 흉선 | 있음 | 2/1 | left thymus lobe, right thymus lobe | BodyParts3D 4.0 |
| 편도 | 있음 | 2/1 | 오른목구멍편도, 왼목구멍편도 | Z-Anatomy |
| 골수 | 없음 | 0/1 |  |  |

### 외피계

| 구조 | 상태 | 일치 수 | 예 | 출처 |
|---|---|---|---|---|
| 전신 피부 표면 | 있음 | 1/1 | 피부 | BodyParts3D 4.0 |
| 머리 피부 | 없음 | 0/1 |  |  |
| 몸통 피부 | 없음 | 0/1 |  |  |
| 상지 피부 | 없음 | 0/1 |  |  |
| 하지 피부 | 없음 | 0/1 |  |  |
| 피하조직 | 있음 | 6/1 | Subcutaneous acromial bursa, Subcutaneous bursa of lateral malleolus, Subcutaneous bursa of tuberosity of tibia, Subcutaneous calcaneal bursa | Z-Anatomy |
| 손발톱 | 있음 | 2/1 | left nail plate, right nail plate | Z-Anatomy |
| 눈썹 | 있음 | 1/1 | eyebrow | BodyParts3D 4.0 |

### 생식계

| 구조 | 상태 | 일치 수 | 예 | 출처 |
|---|---|---|---|---|
| 고환 | 있음 | 2/2 | 오른고환, 왼고환 | BodyParts3D 4.0 |
| 부고환 | 있음 | 2/2 | 오른부고환, 왼부고환 | BodyParts3D 4.0 |
| 정관 | 없음 | 0/1 |  |  |
| 정낭 | 있음 | 2/2 | 오른정낭, 왼정낭 | BodyParts3D 4.0 |
| 전립샘 | 있음 | 1/1 | 전립샘 | BodyParts3D 4.0 |
| 요도(남성) | 있음 | 1/1 | 요도 | BodyParts3D 4.0 |
| 외부 생식기관(남성) | 있음 | 9/2 | corpus cavernosum penis, corpus spongiosum of penis, deep dorsal vein of penis, glans penis | BodyParts3D 4.0 |
| 난소 | 없음 | 0/1 |  |  |
| 자궁관 | 없음 | 0/1 |  |  |
| 자궁 | 없음 | 0/1 |  |  |
| 자궁내막 | 없음 | 0/1 |  |  |
| 자궁경부 | 없음 | 0/1 |  |  |
| 질 | 없음 | 0/1 |  |  |
| 외부 생식기관(여성) | 없음 | 0/1 |  |  |
| 유방 | 없음 | 0/1 |  |  |
