# 전신 해부학 DB 도구 공통 (STEP 05-A, 개발 도구 — 수업 범위 밖)
# 원본(raw-models/, raw-data/, references/)은 Git 제외. 가공 결과 중 공개 가능한 것만 content/anatomy/registry/에 쓴다.
import hashlib
import json
import os
import re
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'tools', 'out', 'anatomy')          # 중간 결과 (Git 제외)
REG = os.path.join(ROOT, 'content', 'anatomy', 'registry')   # 공개 결과
TODAY = date.today().isoformat()

SYSTEMS = ['skeletal', 'muscular', 'nervous', 'cardiovascular', 'respiratory', 'digestive', 'urinary', 'endocrine',
           'lymphatic_immune', 'integumentary', 'reproductive']
SYSTEM_KO = {'skeletal': '골격계', 'muscular': '근육계', 'nervous': '신경계·감각기관', 'cardiovascular': '심혈관계', 'respiratory': '호흡기계',
             'digestive': '소화기계', 'urinary': '비뇨기계', 'endocrine': '내분비계', 'lymphatic_immune': '림프·면역계',
             'integumentary': '외피계', 'reproductive': '생식계'}
LEVELS = ['BODY', 'REGION', 'ORGAN', 'ORGAN_PART', 'TISSUE', 'FUNCTIONAL_UNIT', 'CELL', 'ORGANELLE', 'MOLECULAR', 'UNKNOWN']
REGIONS = ['whole_body', 'head', 'face', 'neck', 'chest', 'abdomen', 'pelvis', 'back', 'vertebral_column', 'shoulder', 'upper_arm',
           'forearm', 'hand', 'hip', 'thigh', 'lower_leg', 'foot']
REGION_KO = {'whole_body': '전신', 'head': '머리', 'face': '얼굴', 'neck': '목', 'chest': '가슴', 'abdomen': '복부', 'pelvis': '골반', 'back': '등',
             'vertebral_column': '척주', 'shoulder': '어깨', 'upper_arm': '위팔', 'forearm': '아래팔', 'hand': '손', 'hip': '엉덩이',
             'thigh': '넓적다리', 'lower_leg': '종아리', 'foot': '발'}
LATERALITY = ['LEFT', 'RIGHT', 'BILATERAL', 'MIDLINE', 'NOT_APPLICABLE', 'UNKNOWN']
MODEL_STATUS = ['MISSING', 'UNKNOWN', 'SOURCE_AVAILABLE', 'SOURCE_DOWNLOADED', 'CONVERSION_PENDING', 'CONVERTED', 'INTEGRATED', 'CONCEPTUAL']
REL_TYPES = ['IS_A', 'PART_OF', 'HAS_PART', 'CONNECTED_TO', 'CONTINUOUS_WITH', 'ADJACENT_TO', 'LOCATED_IN', 'SUPPLIED_BY', 'DRAINED_BY',
             'INNERVATED_BY', 'ARTICULATES_WITH', 'ATTACHES_TO', 'CONTAINS', 'COMPOSED_OF']
FMA_RE = re.compile(r'^FMA:\d+$')
UBERON_RE = re.compile(r'^UBERON:\d{7}$')
CL_RE = re.compile(r'^CL:\d{7}$')
GO_RE = re.compile(r'^GO:\d{7}$')


def ensure(path):
    os.makedirs(path, exist_ok=True)
    return path


def jdump(path, obj, compact=False):
    ensure(os.path.dirname(path))
    with open(path, 'w', encoding='utf-8') as f:
        if compact:
            json.dump(obj, f, ensure_ascii=False, separators=(',', ':'))
        else:
            json.dump(obj, f, ensure_ascii=False, indent=1)
    return os.path.getsize(path)


def jload(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def slug(text):
    s = re.sub(r'[^a-z0-9]+', '_', text.lower()).strip('_')
    return s[:80] or 'x'


def fma(n):
    # 'FMA7088' / 'FMA:7088' → 'FMA:7088'
    m = re.match(r'^FMA:?(\d+)$', str(n).strip())
    return 'FMA:' + m.group(1) if m else None


# 개념 파일은 기본값과 같은 필드를 생략해 크기를 줄인다(파일 머리의 defaults). 읽을 때 load_concepts()가 채운다.
CONCEPT_DEFAULTS = {
    'name_ko': None, 'name_latin': None, 'synonyms_ko': [], 'synonyms_en': [], 'synonyms_en_related': [], 'answer_synonyms_ko': [], 'abbreviations': [],
    'fma_id': None, 'fma_ids_all': [], 'uberon_id': None, 'external_ids': {}, 'definition_en': None, 'anatomical_systems': [], 'system_source': None,
    'anatomical_region': [], 'region_source': None, 'anatomical_level': 'UNKNOWN', 'level_source': None, 'laterality': 'UNKNOWN', 'laterality_source': None,
    'sex_specificity': 'UNSPECIFIED', 'developmental_stage': 'ADULT_OR_UNSPECIFIED', 'is_a_ids': [], 'parent_ids': [], 'child_ids': [], 'relationship_ids': [],
    'asset_ids': [], 'asset_nodes': [], 'functional_unit_ids': [], 'related_mechanisms': [], 'source_ids': [], 'terminology_status': 'TRANSLATION_NEEDED',
    'model_status': 'UNKNOWN', 'model_sources': {}, 'verification_status': 'STRUCTURE_IMPORTED (온톨로지·원본 목록 기반, 전문가 검토 전)', 'notes': [],
}


def compact_concept(rec):
    return {k: v for k, v in rec.items() if k not in CONCEPT_DEFAULTS or CONCEPT_DEFAULTS[k] != v or k in ('model_status',)}


def load_concepts(reg_dir=None):
    import glob as _glob
    out = {}
    for f in sorted(_glob.glob(os.path.join(reg_dir or REG, 'concepts', '*.json'))):
        doc = jload(f)
        d = doc.get('defaults') or {}
        for c in doc['concepts']:
            full = {k: (list(v) if isinstance(v, list) else (dict(v) if isinstance(v, dict) else v)) for k, v in d.items()}
            full.update(c)
            out[full['anatomical_id']] = full
    return out


def laterality_from_name(name):
    # 이름 맨 앞의 left/right가 우선이다 (예: "right anterior branch of … of left coronary artery" → RIGHT)
    n = name.lower()
    if re.match(r'^(left|lt\.?) ', n):
        return 'LEFT'
    if re.match(r'^(right|rt\.?) ', n):
        return 'RIGHT'
    if ' of left ' in n or n.endswith(' left') or n.endswith('.l'):
        return 'LEFT'
    if ' of right ' in n or n.endswith(' right') or n.endswith('.r'):
        return 'RIGHT'
    return None
