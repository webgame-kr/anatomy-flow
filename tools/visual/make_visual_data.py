# STEP 05-F 시각 데이터 생성 (개발 도구): content/visual/*.json + docs/development 레지스트리 사본
# 색·거칠기 등은 시각 재질 설정이며 측정한 조직 광학 물성이 아니다(source: VISUAL_SETTING).
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# id, 조직, 자연색, 교육색(계통 구분), 거칠기, 무늬, 배율(1/m), 요철, 얼룩, 얼룩색, 부드러운 빛(색, wrap), 마개(색, 방식)
BODY = [
    ('skin', 'Skin', '#d9a98a', '#e0b394', .62, 'skin', 900, .5, .28, '#c98f78', ('#8a2b1c', .45), ('#c77f6f', 'solid')),
    ('skeletal_muscle', 'Skeletal Muscle', '#8f2f2b', '#b8433f', 0.52, 'fiber', 950, 1.0, 0.42, '#6f5a58', ('#5c0f0c', 0.3), ('#8c3a36', 'solid')),
    ('cardiac_muscle', 'Cardiac Muscle', '#8d2d2a', '#b03a3a', 0.46, 'fiber', 620, 0.3, 0.3, '#76514f', ('#5c0f0c', 0.3), ('#8a3835', 'solid')),
    ('heart_cavity', 'Endocardial surface (chamber volume)', '#8c4745', '#a8504d', .5, 'mottle', 300, .3, .2, '#8d6260', ('#500f0c', .25), ('#5a1c1c', 'hollow')),
    ('smooth_muscle', 'Smooth Muscle', '#b5695f', '#c97a6c', .5, 'mottle', 350, .4, .3, '#a06a60', ('#5c1a14', .3), ('#b06a60', 'solid')),
    ('papillary', 'Papillary Muscle', '#9a3d38', '#b5534c', .46, 'fiber', 700, .9, .4, '#7a5552', ('#5c0f0c', .3), ('#8c3a36', 'solid')),
    ('valve', 'Valve (fibrous connective tissue)', '#e2cfae', '#e8d4a8', .42, 'mottle', 500, .2, .15, '#cdb28c', ('#7a4a30', .5), ('#dcc6a2', 'solid')),
    ('tendon', 'Tendon', '#e3dccb', '#e8e0cc', .42, 'fiber', 1100, .6, .25, '#c4b8a0', ('#5c4630', .25), ('#ddd4c0', 'solid')),
    ('ligament', 'Ligament', '#d8c9a4', '#d9c690', .5, 'fiber', 900, .6, .25, '#b9a67e', ('#54401e', .25), ('#d2c29c', 'solid')),
    ('bone', 'Cortical Bone', '#ded3ba', '#e6dcc0', 0.68, 'bone', 420, 0.45, 0.32, '#b8a27c', ('#5a4628', 0.2), ('#d9b79c', 'solid')),
    ('tooth', 'Tooth', '#ece5d4', '#f0ead8', .28, 'mottle', 400, .1, .1, '#d8cbb0', ('#5a4a30', .3), ('#e0d4bc', 'solid')),
    ('cartilage', 'Hyaline Cartilage', '#b9cdd0', '#a9cfd6', .34, 'mottle', 350, .15, .15, '#a3bcc2', ('#2c4a52', .5), ('#b4c8cc', 'solid')),
    ('fat', 'Adipose Tissue', '#e8cf8c', '#f0d88c', .5, 'fat', 260, 1.4, .3, '#d2a860', ('#7a4e10', .45), ('#e6cf90', 'solid')),
    ('artery', 'Artery', '#b23a36', '#c9302c', .38, 'vessel', 500, .25, .2, '#944844', ('#6a1010', .3), ('#b5524c', 'hollow')),
    ('vein', 'Vein', '#4d5f92', '#3d5fb0', .42, 'vessel', 500, .25, .2, '#5a5a80', ('#141c4a', .3), ('#5a688f', 'hollow')),
    ('pulmonary_artery', 'Pulmonary artery', '#5a62a0', '#4a66b8', .4, 'vessel', 500, .25, .2, '#5c5c88', ('#161c50', .3), ('#5a688f', 'hollow')),
    ('pulmonary_vein', 'Pulmonary vein', '#b24a52', '#cc4454', .4, 'vessel', 500, .25, .2, '#945058', ('#5a1018', .3), ('#b5524c', 'hollow')),
    ('portal_vein', 'Portal vein', '#6f5490', '#7a55a6', .42, 'vessel', 500, .25, .2, '#665078', ('#2a1244', .3), ('#6a5684', 'hollow')),
    ('lymph_vessel', 'Lymphatic', '#b9c78c', '#b4cc70', .45, 'vessel', 500, .2, .15, '#a0ac78', ('#3a4818', .3), ('#b0bc88', 'hollow')),
    ('nerve', 'Nerve', '#e0c56a', '#f0c840', .48, 'fiber', 1300, .35, .2, '#c4a450', ('#6a4e10', .35), ('#dcc470', 'solid')),
    ('brain', 'Brain Tissue', '#d8ada0', '#e2b8a4', 0.44, 'mottle', 260, 0.12, 0.22, '#bb8580', ('#7a2a24', 0.45), ('#e0c8bc', 'solid')),
    ('csf', 'CSF space', '#8fb6cf', '#7ab2d8', .2, 'none', 100, 0, 0, '#ffffff', ('#1c3c54', .4), ('#7fa6c0', 'hollow')),
    ('lung', 'Lung Tissue', '#d9a6a2', '#e6aeb0', 0.6, 'lung', 330, 0.05, 0.18, '#a5787a', ('#80302c', 0.4), ('#cf9c98', 'solid')),
    ('airway', 'Airway', '#d9aca0', '#dcb0a8', .46, 'vessel', 400, .3, .2, '#b88a80', ('#6a2a20', .3), ('#c89c92', 'hollow')),
    ('liver', 'Liver Tissue', '#7c3429', '#9a4634', 0.4, 'lobule', 520, 0.04, 0.12, '#6a4038', ('#4a0e08', 0.3), ('#7a3a30', 'solid')),
    ('bile', 'Gallbladder / bile duct', '#5f7a3c', '#6b9444', .34, 'mottle', 350, .2, .2, '#566a34', ('#1c2c08', .4), ('#5f743c', 'hollow')),
    ('kidney', 'Kidney Tissue', '#7d3a33', '#9c4a40', 0.38, 'mottle', 350, 0.06, 0.16, '#6c443e', ('#4a100a', 0.3), ('#8c4c42', 'solid')),
    ('urinary', 'Urinary tract', '#d8b07c', '#e0b860', .44, 'mottle', 400, .25, .2, '#b88e60', ('#6a4010', .35), ('#cfa87c', 'hollow')),
    ('gut', 'Digestive wall', '#d49a88', '#dfa58c', 0.42, 'mottle', 320, 0.12, 0.18, '#b87468', ('#7a2a1c', 0.4), ('#c98c7c', 'hollow')),
    ('gland', 'Glandular Tissue', '#c08a6a', '#d09868', 0.48, 'lobule', 420, 0.08, 0.16, '#a0684c', ('#5a2410', 0.35), ('#b88468', 'solid')),
    # 림프절(Z-Anatomy 위치 표시 형상): 작아서 지라색(어두운 자주)이면 어두운 배경에 묻힌다 → 림프관 계열의 밝은 색(2026-12-04 사용자 요청)
    ('lymph_node', 'Lymph node (schematic)', '#c9d68e', '#c4dc78', .45, 'mottle', 350, .12, .15, '#a8b478', ('#3a4818', .3), ('#c0cc88', 'solid')),
    ('spleen', 'Lymphoid organ', '#6f3246', '#85406a', 0.42, 'lobule', 450, 0.04, 0.14, '#5c3848', ('#3a0a1c', 0.3), ('#70384a', 'solid')),
    ('repro', 'Reproductive tissue', '#c38a86', '#cf8c94', .46, 'mottle', 350, .3, .25, '#a86c6c', ('#6a1e1e', .35), ('#b87f7c', 'solid')),
    ('eye', 'Eye (sclera)', '#ece6de', '#f0eae0', .22, 'mottle', 300, .05, .1, '#e0c8bc', ('#5a3a30', .3), ('#d8d0c8', 'hollow')),
    ('thyroid', 'Thyroid', '#a9564c', '#c06a5c', 0.46, 'lobule', 480, 0.1, 0.2, '#8a4c44', ('#5a140c', 0.3), ('#a05c52', 'solid')),
    ('connective', 'Connective Tissue / fascia', '#d9cdbd', '#ddd0bc', .55, 'fiber', 900, .35, .2, '#bfae98', ('#5a4430', .25), ('#d2c6b4', 'solid')),
]
# 미세: 색은 기존 교육색(의사색)을 유지하고 표면 표현만 바꾼다
MICRO = [
    ('cell_membrane', 'Cell Membrane', 0.42, 'membrane', 60, 0.08, 0.08, ('#503028', 0.4), 0.5, 'none'),
    ('cytoplasm', 'Cytoplasm', 0.5, 'membrane', 40, 0.04, 0.06, ('#40302a', 0.4), 0.35, 'none'),
    ('nucleus', 'Nucleus', 0.46, 'mottle', 60, 0.22, 0.28, ('#2a2050', 0.4), 0, 'solid'),
    ('organelle', 'Organelle', 0.44, 'mottle', 40, 0.1, 0.2, ('#3a1c10', 0.35), 0, 'solid'),
    ('micro_epithelium', 'Epithelium / tissue layer', 0.52, 'mottle', 45, 0.12, 0.16, ('#6a2a1c', 0.45), 0, 'solid'),
    ('micro_matrix', 'Extracellular matrix', 0.62, 'fiber', 90, 0.2, 0.16, ('#5a3a20', 0.35), 0.25, 'solid'),
    ('micro_fat', 'Adipose (micro)', 0.4, 'mottle', 12, 0.04, 0.06, ('#8a5a10', 0.55), 0.25, 'solid'),
    ('micro_muscle', 'Muscle (micro)', .48, 'fiber', 55, .9, .35, ('#5c0f0c', .35), 0, 'solid'),
    ('micro_vessel', 'Capillary / vessel (micro)', 0.4, 'mottle', 50, 0.05, 0.08, ('#6a1010', 0.4), 0.3, 'hollow'),
    ('micro_blood', 'Blood cell', .36, 'none', 10, 0, 0, ('#6a0c10', .45), 0, 'solid'),
    ('micro_striated', 'Striated tubule bundle (micro)', .5, 'fiber', 90, .35, .3, ('#6a2a1c', .4), 0, 'solid'),
    ('micro_bone', 'Bone (micro)', 0.66, 'bone', 40, 0.2, 0.35, ('#5a4628', 0.25), 0, 'solid'),
    ('micro_neural', 'Neural (micro)', 0.44, 'mottle', 60, 0.08, 0.12, ('#6a4a10', 0.45), 0, 'solid'),
    ('molecular_protein', 'Molecular Protein', 0.5, 'mottle', 26, 0.08, 0.12, ('#1a1a30', 0.3), 0, 'none'),
    ('molecular_lipid', 'Lipid', .45, 'none', 10, 0, 0, ('#5a4010', .4), 0, 'none'),
    ('pathological', 'Pathological Tissue', 0.46, 'lobule', 50, 0.3, 0.3, ('#6a1010', 0.4), 0, 'solid'),
    ('micro_lipid_deposit', 'Lipid deposit (pathology)', .36, 'fat', 26, .9, .3, ('#8a5a10', .5), 0, 'solid'),
    ('micro_fluid', 'Fluid / lumen', .15, 'none', 10, 0, 0, ('#103040', .4), .3, 'none'),
    ('micro_generic', 'Micro generic', 0.5, 'mottle', 60, 0.1, 0.12, ('#3a2a20', 0.3), 0, 'solid'),
]
RULES = [
    # 미세 (재질 이름 → 조직)
    ('micro', r'^(membrane|envelope|head_group|surfactant)$', 'cell_membrane'), ('micro', r'^(cytoplasm|colloid)$', 'cytoplasm'), ('micro', r'^(nucleus|nucleolus|chromatin)$', 'nucleus'),
    ('micro', r'^(mito|mito_inner|rer|ser|golgi|ribosome|lysosome|peroxisome|vesicle|synaptic_vesicle|granule.*|centriole|cytoskeleton)$', 'organelle'),
    # 05-G 새 모델 재질
    ('micro', r'^(detrusor|muscle_(longitudinal|circular|oblique)|uterus_(wall|ant)|sphincter_(smooth|skeletal)|vagina_wall)$', 'micro_muscle'), ('micro', r'^(hra_bone|bone_new|bone_lamina)$', 'micro_bone'),
    ('micro', r'^(cart_.*|tectorial|basilar|reissner|ligament_pale|broad_ligament|hra_(capsule|hilum))$', 'micro_matrix'), ('micro', r'^(scala|endolymph|lumen_faint|orifice)$', 'micro_fluid'),
    ('micro', r'^(chondro_.*|osteoblast|osteoclast|hair_(inner|outer)|pillar|deiters|hensen|stereocilia|stria|urothelium|rugae|stomach_outer|bladder_(dome|base)|trigone|cervix|tube_wall|fimbria|ovary_.*|urethra|prostate|skin_pale|corpus_luteum)$', 'micro_epithelium'), ('micro', r'^(fat_pale|pelvis_fat)$', 'micro_fat'),
    ('micro', r'^renal_medulla$', 'micro_striated'), ('micro', r'^renal_pelvis$', 'micro_vessel'), ('micro', r'^renal_', 'micro_epithelium'),
    ('micro', r'^(erythema|eschar|bruise|scar|fibrin)$', 'pathological'), ('micro', r'^lipid$', 'micro_lipid_deposit'), ('micro', r'^(adipose|hypodermis)$', 'micro_fat'),
    ('micro', r'^(rbc|platelet|lymphocyte_zone)$', 'micro_blood'), ('micro', r'^(muscle|muscle_light|smooth_muscle|muscularis)$', 'micro_muscle'),
    ('micro', r'^(collagen|elastic|ecm|adventitia|basement|capsule|dermis|serosa|submucosa|bowman)$', 'micro_matrix'),
    ('micro', r'^(capillary|endothelium|artery_wall|vein_wall|glomerulus|sinusoid|portal_vein|hepatic_artery|central_vein|pulm_artery|pulm_vein|fetal_capillary|canal|bile|lymph|lacteal|urinary)$', 'micro_vessel'),
    ('micro', r'^(bone_matrix|bone|osteon_lamella|cartilage_matrix)$', 'micro_bone'), ('micro', r'^(axon|neuron|glia|astro|microglia|myelin|receptor_capsule)$', 'micro_neural'),
    ('micro', r'^(filtrate|air|water|lumen_blood|maternal_blood|mucus|antrum|zona)$', 'micro_fluid'), ('micro', r'^(tail|cholesterol)$', 'molecular_lipid'),
    ('micro', r'^(channel|pump|transporter|aquaporin|receptor|actin|myosin|titin|glyco|ion_.*|glucose|o2|co2|surf.*|mol.*|chain.*)', 'molecular_protein'),
    ('micro', r'^(epithelium|epidermis|keratin|stratum.*|tubule|podocyte|hepatocyte|alveolar_wall|type1|type2|airway|villus|mucosa|gland|parietal|chief|goblet|endometrium|trophoblast|islet|alpha|beta|delta|acinar|cortex.*|medulla.*|follicle_cell|granulosa|theca|red_pulp|white_pulp|germinal|marrow|stratum_basale|sebaceous|sweat)$', 'micro_epithelium'),
    # 노드 이름으로 정하는 것: 심방·심실 '내강' 입체(BodyParts3D FJ2422–2425)는 근육이 아니라 빈 공간이다 → 단면에서 속 찬 근육처럼 칠하지 않는다
    ('node', r'^za_.*_nodes?(_[lr])?$', 'lymph_node'),
    ('node', r'^FJ242[2-5]$', 'heart_cavity'), ('node', r'^heart_wall_(lv_free|rv_free|septum)$', 'cardiac_muscle'), ('node', r'^heart_papillary_', 'papillary'),
    # 전신
    ('body', r'lung', 'lung'), ('body', r'thyroid', 'thyroid'), ('body', r'skin', 'skin'), ('body', r'papillary', 'papillary'), ('body', r'valve', 'valve'), ('body', r'heart_cavity', 'heart_cavity'), ('body', r'heart', 'cardiac_muscle'),
    ('body', r'pulmonary_artery|pulm_artery', 'pulmonary_artery'), ('body', r'pulmonary_vein|pulm_vein', 'pulmonary_vein'), ('body', r'portal', 'portal_vein'), ('body', r'artery', 'artery'), ('body', r'vein', 'vein'),
    ('body', r'airway_cartilage|cartilage', 'cartilage'), ('body', r'airway', 'airway'), ('body', r'tooth', 'tooth'), ('body', r'bone', 'bone'), ('body', r'tendon', 'tendon'), ('body', r'ligament', 'ligament'), ('body', r'muscle', 'skeletal_muscle'),
    ('body', r'cns|neural', 'brain'), ('body', r'csf', 'csf'), ('body', r'nerve|vagus|sympathetic', 'nerve'), ('body', r'eye', 'eye'), ('body', r'liver', 'liver'), ('body', r'bile', 'bile'), ('body', r'kidney', 'kidney'),
    ('body', r'urinary', 'urinary'), ('body', r'gut', 'gut'), ('body', r'spleen|lymphoid', 'spleen'), ('body', r'gland|adrenal', 'gland'), ('body', r'repro', 'repro'),
]


def L(i, ko, key, fill, rim, hemi, exposure, ao):
    f = lambda t: {'x': t[0], 'y': t[1], 'z': t[2], 'color': t[3], 'intensity': t[4]}  # noqa: E731
    return {'id': i, 'name_ko': ko, 'key': f(key), 'fill': f(fill), 'rim': f(rim), 'hemi': {'sky': hemi[0], 'ground': hemi[1], 'intensity': hemi[2]}, 'exposure': exposure, 'ao': {'radius': ao[0], 'strength': ao[1]}}


LIGHTS = [
    L('full_body_studio', '전신 스튜디오', (-.55, .75, .75, '#fff4e8', 2.1), (.8, .1, .6, '#dfe8ff', .55), (.35, .5, -.95, '#e6efff', 1.3), ('#dfe6f2', '#4a4440', .35), 1.0, (.045, .95)),
    L('organ_focus', '장기 집중', (-.6, .7, .7, '#fff2e4', 2.3), (.85, 0, .5, '#dce6ff', .5), (.45, .55, -.9, '#eef4ff', 1.7), ('#dfe6f2', '#50443e', .3), 1.0, (.07, 1.0)),
    L('tissue_microscopy', '조직', (-.45, .8, .65, '#fff8f0', 1.8), (.7, .2, .7, '#e8f0ff', .75), (.3, .5, -.9, '#ffffff', 1.2), ('#eef2f8', '#6a625c', .55), 1.05, (.06, .8)),
    L('cellular_detail', '세포', (-.5, .7, .7, '#ffffff', 1.7), (.7, .1, .7, '#e6eeff', .8), (.4, .6, -.9, '#dcecff', 1.6), ('#eef2f8', '#6a6a72', .6), 1.05, (.05, .6)),
    L('molecular', '분자', (-.5, .75, .7, '#ffffff', 1.9), (.75, 0, .65, '#e6eeff', .7), (.4, .5, -.9, '#e6f0ff', 1.2), ('#eef2f8', '#5a5a62', .5), 1.0, (.09, 1.15)),
    L('pathology_comparison', '병태 비교(양쪽 같은 조명)', (-.15, .85, .8, '#ffffff', 1.9), (.15, .1, .9, '#ffffff', .6), (0, .6, -.9, '#ffffff', .9), ('#f2f2f2', '#666666', .55), 1.0, (.06, .8)),
    L('flow_learning', '흐름 학습', (-.5, .75, .75, '#fff6ee', 1.8), (.8, .1, .6, '#e6eeff', .7), (.4, .5, -.9, '#e8f0ff', 1.0), ('#f0f3f8', '#7a746e', .6), 1.02, (.05, .7)),
    L('high_contrast_section', '단면', (-.2, .5, .95, '#ffffff', 1.9), (.6, .2, .8, '#ffffff', .6), (.3, .5, -.9, '#e6efff', .8), ('#f4f4f4', '#5a5450', .5), 1.02, (.05, 1.1)),
]
PRESETS = [
    {'id': 'realistic', 'name_ko': '자연 해부', 'color_mode': 'anatomical', 'lighting': 'full_body_studio', 'background': '#24272c', 'ghost': .3, 'note': '조직의 대표적인 자연색. 측정한 실제 색이 아니다.'},
    {'id': 'educational', 'name_ko': '교육용 구분', 'color_mode': 'system', 'lighting': 'full_body_studio', 'background': '#2b2e33', 'ghost': .3, 'note': '구조 구분이 쉬운 색. 동맥 빨강·정맥 파랑은 교육용 약속이며 실제 혈액 색이 아니다.'},
    {'id': 'section', 'name_ko': '단면 관찰', 'color_mode': 'anatomical', 'lighting': 'high_contrast_section', 'background': '#1f2226', 'ghost': .3, 'note': '단면 마개는 시각 보조(개념적 절단면)다.'},
    {'id': 'flow', 'name_ko': '흐름 보기', 'color_mode': 'system', 'lighting': 'flow_learning', 'background': '#22262c', 'ghost': .3, 'note': '혈관·신경을 남기고 나머지를 흐리게 본다.', 'emphasize_layers': ['vessels', 'heart', 'nervous_pns']},
    {'id': 'microscopic', 'name_ko': '조직·세포', 'color_mode': 'anatomical', 'lighting': 'tissue_microscopy', 'background': '#22262b', 'ghost': .3, 'note': '미세 구조 색은 교육용 의사색(염색 색 아님).'},
    {'id': 'molecular', 'name_ko': '분자', 'color_mode': 'anatomical', 'lighting': 'molecular', 'background': '#1d2027', 'ghost': .3, 'note': '정적인 구조 표시. 분자 동역학이 아니다.'},
    {'id': 'pathology', 'name_ko': '병태 비교', 'color_mode': 'anatomical', 'lighting': 'pathology_comparison', 'background': '#2a2d31', 'ghost': .3, 'note': '정상과 병태를 같은 조명으로 본다.'},
]
QUALITY = {
    'low': {'detail': 0, 'soft': 0, 'post': False, 'ao': False, 'outline': False, 'samples': 0, 'shadows': False, 'shadow_map': 0},
    'medium': {'detail': 1, 'soft': 1, 'post': False, 'ao': False, 'outline': False, 'samples': 0, 'shadows': False, 'shadow_map': 0},
    'high': {'detail': 1, 'soft': 1, 'post': True, 'ao': True, 'outline': True, 'samples': 4, 'shadows': False, 'shadow_map': 0},
    'ultra': {'detail': 1, 'soft': 1, 'post': True, 'ao': True, 'outline': True, 'samples': 4, 'shadows': True, 'shadow_map': 2048},
}


def main():
    mats = []
    for (i, t, c, e, r, p, s, b, m, c2, ss, cap) in BODY:
        mats.append({'material_id': i, 'tissue_type': t, 'base_color': c, 'colors': {'anatomical': c, 'system': e, 'cap': cap[0]}, 'roughness': r, 'metalness': 0, 'opacity': 1, 'normal_map': None, 'roughness_map': None,
                     'ambient_occlusion_map': None, 'pattern': p, 'texture_scale': s, 'texture_scale_micro': 40, 'bump': b, 'mottle': m, 'color2': c2, 'subsurface': {'color': ss[0], 'wrap': ss[1], 'method': 'WRAP_LIGHTING_APPROXIMATION'},
                     'cap_mode': cap[1], 'env': .45, 'visual_mode': 'anatomical', 'source': 'VISUAL_SETTING', 'license': 'CC-BY-4.0 (프로젝트 제작)'})
    for (i, t, r, p, s, b, m, ss, fr, cap) in MICRO:
        mats.append({'material_id': i, 'tissue_type': t, 'base_color': 'keep', 'colors': {'anatomical': 'keep', 'system': 'keep'}, 'roughness': r, 'metalness': 0, 'opacity': None, 'normal_map': None, 'roughness_map': None,
                     'ambient_occlusion_map': None, 'pattern': p, 'texture_scale': s, 'texture_scale_micro': s, 'bump': b, 'mottle': m, 'color2': '#a08a80', 'subsurface': {'color': ss[0], 'wrap': ss[1], 'method': 'WRAP_LIGHTING_APPROXIMATION'},
                     'fresnel': fr, 'cap_mode': cap, 'env': .5, 'visual_mode': 'educational pseudo-color', 'source': 'VISUAL_SETTING', 'license': 'CC-BY-4.0 (프로젝트 제작)'})
    ids = {m['material_id'] for m in mats}
    assert all(t in ids for _, _, t in RULES), [t for _, _, t in RULES if t not in ids]
    note = '시각 재질 설정. 측정한 조직 광학 물성이 아니다. 무늬(절차 질감)는 실제 섬유·소엽의 위치가 아니며 해부 구조로 등록하지 않는다.'
    out = {
        'material-library': {'version': 1, 'note': note, 'rules': [{'scope': a, 'match': b, 'tissue': c} for a, b, c in RULES], 'materials': mats},
        'lighting-presets': {'version': 1, 'note': '조명은 카메라를 따라다닌다(좌표는 화면 오른쪽·위·앞 기준).', 'presets': LIGHTS},
        'visual-presets': {'version': 1, 'note': '보이는 방식만 바꾼다. 해부 ID·생리 상태를 바꾸지 않는다.', 'presets': PRESETS},
        'quality-profiles': {'version': 1, 'note': 'quality-manager의 단계별 시각 효과. 구조·정답·기전은 바꾸지 않는다.', 'profiles': QUALITY},
    }
    d = os.path.join(ROOT, 'content', 'visual')
    os.makedirs(d, exist_ok=True)
    for k, v in out.items():
        json.dump(v, open(os.path.join(d, k + '.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
    dev = os.path.join(ROOT, 'docs', 'development')
    for k, n in (('material-library', 'MEDICAL_MATERIAL_LIBRARY'), ('visual-presets', 'VISUAL_PRESET_REGISTRY'), ('lighting-presets', 'LIGHTING_PRESET_REGISTRY')):
        json.dump(out[k], open(os.path.join(dev, n + '.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
    print(len(mats), 'materials', len(RULES), 'rules')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
