# STEP 08-A1/B1: 약리·미생물 공개 Registry 생성기
# 입력(비공개, Git 제외): references/nursing/analysis/step08/{pharm_A,pharm_B,micro_C}.json, REF_ALIASES.json
# 출력(공개): docs/development/ 의 Registry·인벤토리·충돌 표
# 공개본에는 이름·분류·표적·작용 종류·근거(별칭+쪽)·상태·개수만 둔다.
# 부작용·금기·상호작용·간호 같은 상세 목록은 공개하지 않고 개수만 적는다(교재 내용 복제 방지).
# 슬라이드 별표·대표 약물 표기·반복 등장은 "교수님 강조"가 아니다. 따로 구분해 적는다.
import csv, json, os, re, sys, collections

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
P = lambda *a: os.path.join(ROOT, *a)
SRC = P('references', 'nursing', 'analysis', 'step08')
OUT = P('docs', 'development')
TODAY = '2026-12-02'


def jl(p):
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def jd(p, d):
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write('\n')


def slug(s):
    s = re.sub(r'[^a-z0-9]+', '_', s.lower()).strip('_')
    return s or 'x'


# ---------------------------------------------------------------- 표적 정규화
# (id, 한국어, 영어, 종류, 범위, 모형, 원문 표기 정규식)
T = [
    ('rec.alpha1', 'α1 아드레날린 수용체', 'alpha1 adrenergic receptor', 'receptor', 'human', None, r'^alpha1 adrenergic'),
    ('rec.alpha2', 'α2 아드레날린 수용체', 'alpha2 adrenergic receptor', 'receptor', 'human', None, r'^alpha2( adrenergic|\s*\()'),
    ('rec.alpha', 'α 아드레날린 수용체(하위유형 미표기)', 'alpha adrenergic receptor', 'receptor', 'human', None, r'^alpha adrenergic'),
    ('rec.beta1', 'β1 아드레날린 수용체', 'beta1 adrenergic receptor', 'receptor', 'human', None, r'^beta1 adrenergic'),
    ('rec.beta2', 'β2 아드레날린 수용체', 'beta2 adrenergic receptor', 'receptor', 'human', 'mol.beta2_adrenergic', r'^beta2 adrenergic'),
    ('rec.beta3', 'β3 아드레날린 수용체', 'beta3 adrenergic receptor', 'receptor', 'human', None, r'^beta3'),
    ('rec.beta', 'β 아드레날린 수용체(비선택)', 'beta adrenergic receptor', 'receptor', 'human', None, r'^beta adrenergic'),
    ('rec.muscarinic', '무스카린 수용체', 'muscarinic receptor', 'receptor', 'human', None, r'^muscarinic|^acetylcholine receptor$'),
    ('rec.nicotinic_m', '니코틴 M 수용체(신경근접합부)', 'nicotinic M receptor', 'receptor', 'human', 'mol.nachr', r'^nicotinic m'),
    ('rec.nicotinic_n', '니코틴 N 수용체(신경절)', 'nicotinic N receptor', 'receptor', 'human', None, r'^nicotinic n'),
    ('rec.dopamine', '도파민 수용체', 'dopamine receptor', 'receptor', 'human', None, r'^dopamine receptor|^d2 dopamine|^dopamine d2|^dopamine$'),
    ('rec.h1', '히스타민 H1 수용체', 'histamine H1 receptor', 'receptor', 'human', None, r'^(histamine )?h1 receptor'),
    ('rec.h2', '히스타민 H2 수용체', 'histamine H2 receptor', 'receptor', 'human', None, r'^(histamine )?h2 receptor'),
    ('rec.h3', '히스타민 H3 수용체', 'histamine H3 receptor', 'receptor', 'human', None, r'^h3 receptor'),
    ('rec.h4', '히스타민 H4 수용체', 'histamine H4 receptor', 'receptor', 'human', None, r'^h4 receptor'),
    ('rec.5ht', '세로토닌 수용체', 'serotonin receptor', 'receptor', 'human', None, r'^5-ht'),
    ('rec.gaba_a', 'GABA-A 수용체', 'GABA-A receptor', 'receptor', 'human', None, r'^gaba-a|^gaba$'),
    ('rec.glutamate', '글루탐산 수용체(NMDA 포함)', 'glutamate receptor', 'receptor', 'human', None, r'^glutamate receptor|^nmda'),
    ('rec.opioid', '아편유사제 수용체', 'opioid receptor', 'receptor', 'human', None, r'^opioid receptor'),
    ('rec.at1', '안지오텐신 II 수용체(AT1)', 'angiotensin II type 1 receptor', 'receptor', 'human', None, r'^at1 receptor|^angiotensin ii receptor'),
    ('rec.aldosterone', '알도스테론(무기질코르티코이드) 수용체', 'mineralocorticoid receptor', 'receptor', 'human', None, r'^aldosterone receptor'),
    ('rec.insulin', '인슐린 수용체', 'insulin receptor', 'receptor', 'human', None, r'^insulin receptor'),
    ('rec.glp1', 'GLP-1 수용체', 'GLP-1 receptor', 'receptor', 'human', None, r'^glp-1|^gip receptor'),
    ('rec.gnrh', 'GnRH 수용체', 'GnRH receptor', 'receptor', 'human', None, r'^gnrh'),
    ('rec.nuclear_hormone', '핵수용체(에스트로겐·안드로겐·갑상샘호르몬·레티노이드 등)', 'nuclear hormone receptor', 'receptor', 'human', None, r'^(estrogen|androgen|thyroid hormone|retinoid) receptor|^nuclear receptor'),
    ('rec.leukotriene', '류코트리엔 수용체', 'leukotriene receptor', 'receptor', 'human', None, r'^leukotriene'),
    ('rec.adenosine', '아데노신 수용체', 'adenosine receptor', 'receptor', 'human', None, r'^adenosine receptor'),
    ('rec.p2y12', 'P2Y12 ADP 수용체', 'P2Y12 receptor', 'receptor', 'human', None, r'^p2y12'),
    ('rec.gp2b3a', '당단백 IIb/IIIa 수용체', 'GP IIb/IIIa', 'receptor', 'human', None, r'^gp iib'),
    ('rec.par1', 'PAR-1(트롬빈 수용체)', 'PAR-1', 'receptor', 'human', None, r'^par-1'),
    ('rec.npr', '나트륨이뇨펩타이드 수용체', 'natriuretic peptide receptor', 'receptor', 'human', None, r'^natriuretic'),
    ('ch.nav', '전압개폐 Na⁺ 통로', 'voltage-gated sodium channel', 'ion_channel', 'human', 'mol.nav15', r'^voltage-gated sodium|^na\+ channel|^late na\+'),
    ('ch.cav', 'Ca²⁺ 통로(L·T·N형)', 'calcium channel', 'ion_channel', 'human', 'mol.cav11', r'calcium channel|ca2\+ channel'),
    ('ch.k', 'K⁺ 통로(심장·혈관·β세포 KATP 포함)', 'potassium channel', 'ion_channel', 'human', 'mol.kv_chimera', r'k\+ channel'),
    ('tr.sert', '세로토닌 재흡수 운반체', 'serotonin transporter', 'transporter', 'human', None, r'^serotonin reuptake'),
    ('tr.net', '노르에피네프린 재흡수 운반체', 'norepinephrine transporter', 'transporter', 'human', None, r'^norepinephrine reuptake'),
    ('tr.gaba', 'GABA 재흡수', 'GABA reuptake', 'transporter', 'human', None, r'^gaba reuptake'),
    ('tr.vmat', '소포 모노아민 저장', 'vesicular monoamine storage', 'transporter', 'human', None, r'^vesicular monoamine'),
    ('tr.nkcc2', 'Na⁺-K⁺-2Cl⁻ 공동수송체(헨레고리 오름다리)', 'NKCC2', 'transporter', 'human', None, r'^na\+-k\+-2cl'),
    ('tr.ncc', 'Na⁺-Cl⁻ 공동수송체(먼쪽세관)', 'NCC', 'transporter', 'human', None, r'^na\+-cl'),
    ('tr.sglt2', 'SGLT2', 'SGLT2', 'transporter', 'human', None, r'^sglt2'),
    ('enz.na_k_atpase', 'Na⁺/K⁺-ATPase', 'Na+/K+-ATPase', 'enzyme', 'human', 'mol.na_k_atpase', r'^na\+/k\+-atpase'),
    ('enz.proton_pump', '양성자 펌프(H⁺/K⁺-ATPase)', 'proton pump', 'enzyme', 'human', None, r'proton pump'),
    ('enz.ache', '아세틸콜린에스터레이스', 'acetylcholinesterase', 'enzyme', 'human', 'mol.acetylcholinesterase', r'^acetylcholinesterase'),
    ('enz.mao', '모노아민 산화효소', 'monoamine oxidase', 'enzyme', 'human', None, r'^monoamine oxidase|^mao'),
    ('enz.comt', 'COMT', 'COMT', 'enzyme', 'human', None, r'^comt'),
    ('enz.catecholamine_synthesis', '카테콜아민 합성 효소(도파 탈카복실화효소·티로신 수산화효소)', 'catecholamine synthesis enzymes', 'enzyme', 'human', None, r'^dopa decarboxylase|^tyrosine hydroxylase'),
    ('enz.gaba_t', 'GABA 아미노기전이효소', 'GABA transaminase', 'enzyme', 'human', None, r'^gaba transaminase'),
    ('enz.cox', '사이클로옥시제네이스(COX)', 'cyclooxygenase', 'enzyme', 'human', None, r'^cox|^cyclooxygenase'),
    ('enz.ace', '안지오텐신 전환효소(ACE)', 'angiotensin-converting enzyme', 'enzyme', 'human', 'mol.ace', r'^ace\b|^angiotensin-converting'),
    ('enz.renin', '레닌', 'renin', 'enzyme', 'human', 'mol.renin', r'^renin'),
    ('enz.neprilysin', '네프릴리신', 'neprilysin', 'enzyme', 'human', None, r'^neprilysin'),
    ('enz.hmg_coa', 'HMG-CoA 환원효소', 'HMG-CoA reductase', 'enzyme', 'human', None, r'^hmg-coa'),
    ('enz.pde', '포스포다이에스터레이스(PDE3·4·5)', 'phosphodiesterase', 'enzyme', 'human', None, r'^pde|^phosphodiesterase'),
    ('enz.gc', '구아닐산 고리화효소', 'guanylate cyclase', 'enzyme', 'human', None, r'^guanyl'),
    ('enz.ca', '탄산탈수효소', 'carbonic anhydrase', 'enzyme', 'human', None, r'^carbonic anhydrase'),
    ('enz.dpp4', 'DPP-4', 'DPP-4', 'enzyme', 'human', None, r'^dpp-4'),
    ('enz.alpha_glucosidase', 'α-글루코시데이스', 'alpha-glucosidase', 'enzyme', 'human', None, r'^alpha-glucosidase'),
    ('enz.tpo', '갑상샘 과산화효소', 'thyroid peroxidase', 'enzyme', 'human', None, r'^thyroid peroxidase'),
    ('enz.aromatase', '아로마테이스·CYP17', 'aromatase / CYP17', 'enzyme', 'human', None, r'^aromatase|^cyp17'),
    ('enz.vkor', '비타민 K 에폭사이드 환원효소', 'vitamin K epoxide reductase', 'enzyme', 'human', None, r'^vitamin k'),
    ('enz.coag', '응고 인자·항트롬빈·트롬빈·플라스미노겐', 'coagulation / fibrinolysis proteins', 'enzyme', 'human', None, r'^antithrombin|^factor xa|^thrombin|^plasminogen'),
    ('enz.dhfr', '다이하이드로엽산 환원효소(사람)', 'dihydrofolate reductase', 'enzyme', 'human', None, r'^dihydrofolate reductase'),
    ('enz.ts', '티미딜산 합성효소', 'thymidylate synthase', 'enzyme', 'human', None, r'^thymidylate'),
    ('enz.topo2', '토포아이소머레이스 II(사람)', 'topoisomerase II', 'enzyme', 'human', None, r'^topoisomerase ii'),
    ('enz.kinase', '단백질 인산화효소(티로신 키네이스·CDK·mTOR·BRAF·MEK 등)', 'protein kinases', 'enzyme', 'human', None, r'kinase|^alk$|^egfr|^her2|^cdk4|^mek'),
    ('enz.proteasome_hdac', '프로테아좀·HDAC', 'proteasome / HDAC', 'enzyme', 'human', None, r'^proteasome|^hdac'),
    ('enz.pcsk9', 'PCSK9', 'PCSK9', 'other', 'human', None, r'^pcsk9'),
    ('other.dna', 'DNA(사람 세포)', 'DNA', 'other', 'human', None, r'^dna$|^dna\(guanine'),
    ('other.microtubule', '미세관(튜불린)', 'microtubule', 'other', 'human', None, r'^microtubule'),
    ('other.immune_surface', '면역세포 표면 표적(CD20·CD38·CD52·CD30·CD3/CD19·PD-1·PD-L1·CTLA-4)', 'immune cell surface targets', 'other', 'human', None, r'^cd\d|^pd-|^ctla'),
    ('other.growth_factor', '성장인자(VEGF·PDGF)', 'growth factors', 'other', 'human', None, r'^vegf|^pdgf'),
    ('other.ige', '유리 IgE', 'free IgE', 'other', 'human', 'mol.igg_antibody', r'ige'),
    ('other.sv2a', 'SV2A(시냅스 소포 단백)', 'SV2A', 'other', 'human', None, r'^sv2a'),
    ('other.release', '전달물질 방출(NE·도파민)', 'transmitter release', 'other', 'human', None, r'release$'),
    ('other.cell_target', '세포·막 표적(파골세포·비만세포막·세동맥 민무늬근·담즙산)', 'cell-level targets', 'other', 'human', None, r'^osteoclast|^mast cell|^arteriolar|^bile acids'),
    # 미생물 표적
    ('mic.pbp', '페니실린 결합 단백(PBP)', 'penicillin-binding proteins', 'enzyme', 'microbial', 'mic.gram_positive_coccus', r'^pbp'),
    ('mic.cell_wall', '세포벽 합성(전구체 포함)', 'cell wall synthesis', 'other', 'microbial', 'mic.gram_positive_coccus', r'^cell wall'),
    ('mic.beta_lactamase', 'β-락타메이스', 'beta-lactamase', 'enzyme', 'microbial', None, r'^beta-lactamase'),
    ('mic.ribosome_50s', '세균 리보솜 50S', 'bacterial 50S subunit', 'other', 'microbial', 'mic.gram_negative_bacillus', r'^50s'),
    ('mic.ribosome_30s', '세균 리보솜 30S·tRNA', 'bacterial 30S subunit', 'other', 'microbial', 'mic.gram_negative_bacillus', r'^30s|^trna'),
    ('mic.gyrase', 'DNA 자이레이스·토포아이소머레이스 IV', 'DNA gyrase / topoisomerase IV', 'enzyme', 'microbial', None, r'^dna gyrase'),
    ('mic.rna_pol', 'DNA 의존 RNA 중합효소·RNA 신장', 'bacterial RNA polymerase', 'enzyme', 'microbial', None, r'rna polymerase|^rna elongation'),
    ('mic.folate', '세균 엽산 합성 단계', 'bacterial folate synthesis', 'other', 'microbial', None, r'folate|dihydropteroate'),
    ('mic.membrane', '세포막(세균·진균)', 'cell membrane', 'other', 'microbial', None, r'^cell membrane'),
    ('mic.renal_dipeptidase', '콩팥 디펩티데이스(항균제 분해 효소, 사람)', 'renal dipeptidase', 'enzyme', 'human', None, r'^renal dipeptidase'),
    ('mic.activation', '혐기균 안에서 활성형 전환', 'activation inside anaerobes', 'other', 'microbial', None, r'혐기균'),
]
TRX = [(t, re.compile(t[6], re.I)) for t in T]


def norm_target(s):
    k = s.strip()
    for t, rx in TRX:
        if rx.search(k):
            return t[0]
    return None


ACTION_KO = {'AGONIST': '작용제', 'PARTIAL_AGONIST': '부분 작용제', 'ANTAGONIST': '길항제', 'ENZYME_INHIBITOR': '효소 억제', 'CHANNEL_BLOCKER': '통로 차단', 'REUPTAKE_INHIBITOR': '재흡수 억제',
             'TRANSPORTER_INHIBITOR': '운반체 억제', 'CELL_WALL_SYNTHESIS_INHIBITOR': '세포벽 합성 억제', 'PROTEIN_SYNTHESIS_INHIBITOR': '단백질 합성 억제', 'NUCLEIC_ACID_SYNTHESIS_INHIBITOR': '핵산 합성 억제',
             'MEMBRANE_DISRUPTION': '막 손상', 'OTHER': '기타'}
EMPH = {'slide_marked_important': 'SLIDE_ASTERISK_MEANING_UNEXPLAINED', 'representative_drug': 'REPRESENTATIVE_WORDING_ON_SLIDE', 'repeated': 'REPEATED_ACROSS_PAGES_DERIVED'}
# 실제 콘텐츠에 쓰인 약물 → 레슨 ID
IN_LESSON = {
    'rx.autonomic': ['bethanechol', 'atropine', 'neostigmine', 'propranolol', 'metoprolol', 'prazosin'],
    'rx.antihypertensive': ['spironolactone', 'nifedipine', 'amlodipine', 'verapamil', 'furosemide'],
    'rx.pharmacokinetics': ['aspirin', 'neostigmine', 'secobarbital'],
    'rx.cns': ['propofol', 'clozapine', 'levodopa', 'carbidopa', 'donepezil', 'morphine', 'acetaminophen'],
    'rx.cardiovascular': ['nitroglycerin', 'sildenafil', 'digoxin', 'clopidogrel', 'aspirin', 'warfarin', 'heparin'],
    'rx.respiratory_gi': ['montelukast', 'ipratropium', 'tiotropium', 'amoxicillin', 'clarithromycin', 'metoclopramide', 'scopolamine', 'sucralfate'],
    'rx.endocrine': ['metformin', 'dapagliflozin', 'glimepiride', 'sitagliptin', 'pioglitazone', 'acarbose', 'levothyroxine', 'methimazole', 'propranolol'],
    'rx.anticancer': ['cyclophosphamide', 'cisplatin', 'carboplatin', 'oxaliplatin', 'fluorouracil', 'doxorubicin', 'paclitaxel', 'tamoxifen', 'trastuzumab', 'pembrolizumab', 'mesna'],
    'rx.antimicrobial': ['penicillin_g', 'amoxicillin', 'amoxicillin_clavulanate', 'clavulanic_acid_clavulanate', 'ceftriaxone', 'cefazolin', 'vancomycin', 'tetracycline', 'doxycycline', 'erythromycin', 'linezolid', 'gentamicin', 'sulfamethoxazole', 'trimethoprim', 'ciprofloxacin', 'metronidazole'],
}
CLASS_MODEL = [('그람양성', '알균', 'mic.gram_positive_coccus'), ('그람음성', '막대균', 'mic.gram_negative_bacillus')]
LESSON_OF = collections.defaultdict(list)
for lid, ds in IN_LESSON.items():
    for d in ds:
        LESSON_OF[d].append(lid)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    al = jl(P('references', 'nursing', 'analysis', 'REF_ALIASES.json'))['aliases']
    f2a = {v['file']: k for k, v in al.items()}
    labels = jl(P('tools', 'references', 'evidence_src.json'))['refs']
    miss = set()

    def ref(r):
        a = f2a.get(r['file'])
        if not a:
            miss.add(r['file'])
            return None
        return f"{a} p{r['page']}"

    def refs(rs):
        out = []
        for r in rs or []:
            x = ref(r)
            if x and x not in out:
                out.append(x)
        return out

    src = {k: jl(os.path.join(SRC, k + '.json')) for k in ('pharm_A', 'pharm_B', 'micro_C')}
    # ---------------- 약물(이름 기준 병합)
    drugs = {}
    raw_unmapped = collections.Counter()
    for sk, d in src.items():
        subj = 'microbiology_antimicrobial' if sk == 'micro_C' else 'pharmacology'
        for x in d['drugs']:
            name = x['generic_name_en'].strip()
            key = slug(name)
            D = drugs.setdefault(key, {'drug_id': 'drug.' + key, 'generic_name_en': name, 'name_ko': x.get('name_ko') or '', 'class_ids': [], 'targets': [], 'refs': [], 'emphasis_kinds': [],
                                       'detail_counts': collections.Counter(), 'trade_name_count': 0, 'organisms_count': 0, 'scope': set(), 'source_sets': set()})
            D['scope'].add(subj)
            D['source_sets'].add(sk)
            for c in x.get('class_ids') or []:
                if c not in D['class_ids']:
                    D['class_ids'].append(c)
            for t in x.get('targets') or []:
                tid = norm_target(t['target'])
                act = t['action'].split(':')[0]
                if not tid:
                    raw_unmapped[t['target']] += 1
                    tid = 'raw.' + slug(t['target'])
                e = {'target_id': tid, 'action': act}
                if e not in D['targets']:
                    D['targets'].append(e)
            for r in refs(x.get('refs')):
                if r not in D['refs']:
                    D['refs'].append(r)
            for e in x.get('emphasis') or []:
                k = EMPH.get(e['kind'], 'OTHER')
                r = ref(e) if e.get('file') else None
                item = {'kind': k, **({'ref': r} if r else {})}
                if item not in D['emphasis_kinds']:
                    D['emphasis_kinds'].append(item)
            for f in ('effects', 'adverse_effects', 'contraindications', 'interactions', 'nursing'):
                D['detail_counts'][f] += len(x.get(f) or [])
            D['trade_name_count'] += len(x.get('trade_names') or [])
            D['organisms_count'] += len(x.get('organisms_as_stated') or [])
    drug_list = []
    for k in sorted(drugs):
        D = drugs[k]
        les = LESSON_OF.get(D['generic_name_en'].lower(), [])
        nm = D['generic_name_en']
        D['entry_kind'] = 'COMBINATION' if re.search(r' \+ |/|%', nm) else ('CLASS_LEVEL_ENTRY' if re.search(r'(inhibitors|blockers|agents|antagonists|agonists)$', nm, re.I) else 'SINGLE_DRUG')
        drug_list.append({**{kk: v for kk, v in D.items() if kk not in ('detail_counts', 'scope', 'source_sets')},
                          'scope': sorted(D['scope']), 'detail_counts_private': dict(D['detail_counts']),
                          'lessons': les, 'status': 'IN_PLAYABLE_LESSON' if les else 'REGISTERED_NOT_TAUGHT', 'evidence_status': 'SOURCE_LISTED' if D['refs'] else 'NO_REF'})
    # ---------------- 분류
    classes = {}
    for sk, d in src.items():
        for c in d['drug_classes']:
            C = classes.setdefault(c['class_id'], {'class_id': c['class_id'], 'name_ko': c.get('name_ko') or '', 'name_en': c.get('name_en') or '', 'parent_class_id': c.get('parent_class_id'),
                                                   'mechanism_own_words': c.get('mechanism_own_words') or '', 'refs': []})
            for r in refs(c.get('refs')):
                if r not in C['refs']:
                    C['refs'].append(r)
    # ---------------- 표적
    tinfo = {t[0]: {'target_id': t[0], 'name_ko': t[1], 'name_en': t[2], 'target_type': t[3], 'organism_scope': t[4], 'model': t[5] or None,
                    'model_status': 'EXPERIMENTAL_STRUCTURE' if (t[5] or '').startswith('mol.') else ('CONCEPTUAL_MODEL' if t[5] else 'MISSING'), 'drugs': [], 'actions': collections.Counter(), 'refs': []} for t in T}
    for D in drug_list:
        for e in D['targets']:
            if e['target_id'] in tinfo:
                ti = tinfo[e['target_id']]
                ti['drugs'].append(D['drug_id'])
                ti['actions'][e['action']] += 1
    for sk, d in src.items():
        for t in d.get('targets') or []:
            tid = norm_target(t.get('name_en') or '') or norm_target(t['target_id'].split('.')[-1].replace('_', ' '))
            if tid in tinfo:
                for r in refs(t.get('refs')):
                    if r not in tinfo[tid]['refs']:
                        tinfo[tid]['refs'].append(r)
    targets = []
    for t in tinfo.values():
        targets.append({**t, 'drugs': sorted(set(t['drugs'])), 'drug_count': len(set(t['drugs'])), 'actions': dict(t['actions'])})
    # ---------------- 수용체 반응 표(R.PA + 7주차)
    A = src['pharm_A']
    rec_rows = []
    for r in A['receptor_organ_table']:
        rs = r['receptor'] if r['receptor'].startswith('alpha2 (') else re.sub(r'^(alpha|beta)(\d?)$', lambda m: m.group(0) + ' adrenergic', r['receptor'].split(' (')[0])
        rec_rows.append({'receptor_as_stated': r['receptor'], 'target_id': norm_target(rs) or None,
                         'organ': r['organ'], 'response': r['response'], 'refs': refs(r['refs'])})
    receptors = [t for t in targets if t['target_type'] == 'receptor']
    for t in receptors:
        t['organ_responses'] = [{k: v for k, v in x.items() if k != 'target_id'} for x in rec_rows if x['target_id'] == t['target_id']]
    # ---------------- 메커니즘 그래프
    nodes, edges = [], []
    for D in drug_list:
        nodes.append({'id': D['drug_id'], 'type': 'drug', 'label': D['generic_name_en']})
        for c in D['class_ids']:
            edges.append({'from': D['drug_id'], 'to': 'class.' + c, 'type': 'IS_A'})
        for e in D['targets']:
            edges.append({'from': D['drug_id'], 'to': e['target_id'], 'type': e['action']})
    for c in classes.values():
        nodes.append({'id': 'class.' + c['class_id'], 'type': 'drug_class', 'label': c['name_ko'] or c['name_en']})
        if c['parent_class_id']:
            edges.append({'from': 'class.' + c['class_id'], 'to': 'class.' + c['parent_class_id'], 'type': 'SUBCLASS_OF'})
    for t in targets:
        nodes.append({'id': t['target_id'], 'type': 'target', 'label': t['name_ko']})
        if t['model']:
            edges.append({'from': t['target_id'], 'to': t['model'], 'type': 'SHOWN_BY_MODEL'})
    organs = {}
    for x in rec_rows:
        if x['target_id']:
            oid = 'organ.' + slug(x['organ']) if slug(x['organ']) != 'x' else 'organ.' + str(abs(hash(x['organ'])) % 10 ** 6)
            organs.setdefault(x['organ'], oid)
            edges.append({'from': x['target_id'], 'to': organs[x['organ']], 'type': 'LOCATED_IN', 'response': x['response'], 'refs': x['refs']})
    for o, oid in organs.items():
        nodes.append({'id': oid, 'type': 'organ', 'label': o})
    ids = {n['id'] for n in nodes}
    for e in edges:
        if e['to'] not in ids and not e['to'].startswith(('mol.', 'org.', 'fu.', 'cell.')):
            nodes.append({'id': e['to'], 'type': 'unresolved', 'label': e['to']})
            ids.add(e['to'])
    # ---------------- 미생물
    Cm = src['micro_C']
    micro = []
    for m in Cm['microorganisms']:
        micro.append({'organism_id': 'mo.' + slug(m['scientific_name']), 'scientific_name': m['scientific_name'], 'name_ko': m.get('name_ko') or '', 'type': m['type'],
                      'morphology_as_stated': m.get('morphology_as_stated') or '', 'gram_as_stated': m.get('gram_as_stated') or '',
                      'structural_features': m.get('structural_features') or [], 'disease_count': len(m.get('diseases') or []),
                      'related_drugs': [slug(x) for x in (m.get('related_drugs') or [])], 'refs': refs(m.get('refs')),
                      'model': None, 'model_status': 'MISSING', 'evidence_status': 'SOURCE_LISTED'})
        mm = micro[-1]
        for g, mo, mid in CLASS_MODEL:
            if mm['type'] == 'bacterium' and mm['gram_as_stated'].startswith(g) and mm['morphology_as_stated'].startswith(mo):
                mm['model'], mm['model_status'] = mid, 'CLASS_CONCEPT_MODEL'
        if mm['type'] == 'fungus' and mm['morphology_as_stated'].startswith('효모'):
            mm['model'], mm['model_status'] = 'mic.yeast', 'CLASS_CONCEPT_MODEL'
    # ---------------- 항균제 기전
    anti = []
    for c in Cm['drug_classes']:
        anti.append({'class_id': c['class_id'], 'name_ko': c.get('name_ko') or '', 'name_en': c.get('name_en') or '', 'parent_class_id': c.get('parent_class_id'),
                     'target_id': norm_target(c.get('target') or '') if c.get('target') else None, 'target_as_stated': c.get('target') or '', 'mechanism_own_words': c.get('mechanism_own_words') or '',
                     'spectrum_as_stated': c.get('spectrum_as_stated') or '', 'cidal_static_as_stated': c.get('cidal_static_as_stated') or '', 'refs': refs(c.get('refs')),
                     'drugs': sorted(D['drug_id'] for D in drug_list if c['class_id'] in D['class_ids'])})
    # ---------------- 강조(교수님 강조와 분리)
    emph_counts = collections.Counter(e['kind'] for D in drug_list for e in D['emphasis_kinds'])
    stated = [{'item': '7주차 자율신경계 약물 전체', 'kind': 'COURSE_PLAN_ASSESSMENT_SCOPE', 'evidence': '1주차 수업계획 쪽에 7주차 퀴즈(진단평가) 범위로 자율신경계 약물이 적혀 있음. 개별 약물 표시는 아님.', 'ref': 'R.P1 p3'}]
    # ---------------- 쓰기
    meta = {'generated_by': 'tools/content/pharm/make_step08_registries.py', 'date': TODAY, 'basis': '강의자료(약리 9개 + 자율신경 표 1개, 미생물 2개). 교재 없음.',
            'privacy': '이름·분류·표적·작용 종류·근거(별칭+쪽)만 공개. 상세 임상 목록은 비공개 추출본에만 있고 여기에는 개수만.', 'reviewer': 'NOT_EXPERT_REVIEWED'}
    jd(os.path.join(OUT, 'DRUG_REGISTRY.json'), {**meta, 'count': len(drug_list), 'drugs': drug_list, 'classes': sorted(classes.values(), key=lambda c: c['class_id'])})
    jd(os.path.join(OUT, 'DRUG_TARGET_REGISTRY.json'), {**meta, 'count': len(targets), 'targets': targets, 'unmapped_target_strings': dict(raw_unmapped)})
    jd(os.path.join(OUT, 'RECEPTOR_REGISTRY.json'), {**meta, 'count': len(receptors), 'receptors': receptors,
                                                      'unassigned_rows': [x for x in rec_rows if not x['target_id']],
                                                      'note': '반응 방향은 자율신경 기관별·수용체별 표(R.PA)와 7주차 강의 기준. 방광 배뇨근 이완 수용체는 두 자료가 다름(β2 vs β3, SOURCE_CONFLICT_REPORT).'})
    jd(os.path.join(OUT, 'PHARMACOLOGY_MECHANISM_GRAPH.json'), {**meta, 'nodes': nodes, 'edges': edges, 'counts': {'nodes': len(nodes), 'edges': len(edges)}})
    jd(os.path.join(OUT, 'MICROORGANISM_REGISTRY.json'), {**meta, 'count': len(micro), 'by_type': dict(collections.Counter(m['type'] for m in micro)), 'organisms': micro,
                                                           'biosecurity': '구조·질병·숙주 반응의 개념 교육만 다룬다. 배양·증식 조건·실험 절차·내성 유도·유전자 조작은 다루지 않는다.'})
    jd(os.path.join(OUT, 'ANTIMICROBIAL_MECHANISM_REGISTRY.json'), {**meta, 'count': len(anti), 'classes': anti,
                                                                     'resistance_concepts': [{'concept': r['concept'], 'refs': refs(r.get('refs'))} for r in Cm.get('resistance_concepts') or []]})
    jd(os.path.join(OUT, 'PROFESSOR_EMPHASIS_REGISTRY.json'), {**meta, 'professor_stated_emphasis': [], 'course_plan_statements': stated,
                                                                'slide_markings_not_professor_emphasis': dict(emph_counts),
                                                                'rule': '교수님이 말이나 글로 중요·시험이라고 밝힌 것만 professor_stated_emphasis에 넣는다. 녹음 전사본이 없어 현재 0건. 슬라이드 별표(의미 설명 없음)·대표 약물 표기·반복 등장은 강조로 세지 않는다.'})
    # CSV
    with open(os.path.join(OUT, 'PHARMACOLOGY_CONTENT_INVENTORY.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['kind', 'id', 'name_en', 'name_ko', 'classes_or_type', 'targets', 'refs', 'status', 'lessons'])
        for D in drug_list:
            if 'pharmacology' in D['scope']:
                w.writerow(['drug', D['drug_id'], D['generic_name_en'], D['name_ko'], ';'.join(D['class_ids']), ';'.join(e['target_id'] + ':' + e['action'] for e in D['targets']), ';'.join(D['refs'][:6]), D['status'], ';'.join(D['lessons'])])
        for sk in ('pharm_A', 'pharm_B'):
            for c in src[sk]['concepts']:
                w.writerow(['concept', c['concept_id'], c.get('name_en') or '', c.get('name_ko') or '', c.get('type') or '', '', ';'.join(refs(c.get('refs'))[:6]), 'REGISTERED_NOT_TAUGHT', ''])
    with open(os.path.join(OUT, 'MICROBIOLOGY_CONTENT_INVENTORY.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['kind', 'id', 'name', 'name_ko', 'type', 'refs', 'model_status', 'status'])
        # 공개 단원(PLAYABLE) 글에 학명·한글명이 나오면 MENTIONED_IN_LESSON (이름이 나온다는 뜻일 뿐 깊이 다룬다는 뜻이 아니다)
        ltext = ''
        for l in json.load(open(os.path.join(ROOT, 'content', 'lessons', 'index.json'), encoding='utf-8'))['lessons']:
            if l.get('status') == 'PLAYABLE':
                ltext += json.dumps(json.load(open(os.path.join(ROOT, *l['url'].split('/')), encoding='utf-8')), ensure_ascii=False).lower()
        for m in micro:
            hit = m['scientific_name'].lower() in ltext or (len(m['name_ko'] or '') >= 3 and m['name_ko'] in ltext)
            w.writerow(['organism', m['organism_id'], m['scientific_name'], m['name_ko'], m['type'], ';'.join(m['refs'][:6]), m['model_status'], 'MENTIONED_IN_LESSON' if hit else 'REGISTERED_NOT_TAUGHT'])
        for c in Cm['concepts']:
            w.writerow(['concept', c['concept_id'], c.get('name_en') or '', c.get('name_ko') or '', c.get('type') or '', ';'.join(refs(c.get('refs'))[:6]), '', 'REGISTERED_NOT_TAUGHT'])
        for k, kind in (('structures', 'structure'), ('immunity', 'immunity'), ('infection_control', 'infection_control'), ('resistance_concepts', 'resistance_concept')):
            for x in Cm.get(k) or []:
                nm = x.get('structure') or x.get('item') or x.get('concept')
                w.writerow([kind, kind + '.' + slug(nm), nm, '', x.get('kind') or x.get('belongs_to') or '', ';'.join(refs(x.get('refs'))[:6]), '', 'REGISTERED_NOT_TAUGHT'])
    with open(os.path.join(OUT, 'DRUG_MICROORGANISM_TARGET_MATRIX.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['organism_id', 'scientific_name', 'type', 'related_drug', 'drug_targets', 'refs'])
        dmap = {D['drug_id'][5:]: D for D in drug_list}
        for m in micro:
            for dr in m['related_drugs'] or ['']:
                D = dmap.get(dr)
                w.writerow([m['organism_id'], m['scientific_name'], m['type'], dr, ';'.join(e['target_id'] for e in D['targets']) if D else ('' if not dr else 'NOT_IN_DRUG_REGISTRY'), ';'.join(m['refs'][:4])])
    with open(os.path.join(OUT, 'TEXTBOOK_COVERAGE_MATRIX.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['alias', 'label', 'pages', 'pages_read', 'unreadable_pages', 'section', 'section_pages', 'lesson_coverage'])
        cov = {'R.P7': 'rx.autonomic', 'R.PA': 'rx.autonomic', 'R.P9': 'rx.antihypertensive'}
        for sk, d in src.items():
            for fl in d['files']:
                a = f2a.get(fl['file'], '?')
                for s in fl.get('sections') or [{'title': '', 'pages': []}]:
                    w.writerow([a, labels.get(a, {}).get('label', ''), fl.get('pages'), fl.get('pages_read'), ' '.join(map(str, fl.get('unreadable_pages') or [])), s.get('title', ''), '-'.join(map(str, s.get('pages') or [])), cov.get(a, 'NOT_COVERED')])
    # 충돌(자체 문장, 쪽만)
    conf = []
    for sk, d in src.items():
        for c in d['conflicts']:
            conf.append({'topic': c['topic'], 'a': (ref(c['a']) or '?') + ' — ' + c['a'].get('claim_own_words', ''), 'b': (ref(c['b']) or '?') + ' — ' + c['b'].get('claim_own_words', '')})
    jd(P('tools', 'out', 's08', 'conflicts.json'), conf)
    print('약물', len(drug_list), '분류', len(classes), '표적', len(targets), '정규화 못 한 표적 표기', sum(raw_unmapped.values()), '미생물', len(micro), '항균 분류', len(anti), '충돌', len(conf))
    print('수업 콘텐츠에 쓰인 약물', sum(1 for D in drug_list if D['lessons']), '별칭 없는 파일', sorted(miss))
    print('정규화 못 한 표기', raw_unmapped.most_common(20))


if __name__ == '__main__':
    main()
