# STEP 05-C: GLB에 EXT_mesh_gpu_instancing 붙이기 (개발 도구, 수업 범위 밖)
# Blender 공장이 남긴 사이드카({템플릿 노드 이름: [Blender 4×4 행렬, ...]})를 읽어
# 템플릿 노드마다 TRANSLATION·ROTATION·SCALE 접근자를 GLB 바이너리 끝에 덧붙인다.
#   - Blender(Z-up) → glTF(Y-up): G = C·M·C⁻¹, C = [[1,0,0],[0,0,1],[0,-1,0]] (export_yup과 같은 변환)
#   - Three.js GLTFLoader가 이 확장을 읽어 InstancedMesh(그리기 1번)로 만든다. 템플릿 메시(Draco)는 한 번만 저장된다.
# 사용: python tools/anatomy/micro_instancer.py <glb> <sidecar.json>
import json
import struct
import sys

import numpy as np

C = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]], dtype=np.float64)
CI = np.linalg.inv(C)


def quat_from_matrix(R):
    t = np.trace(R)
    if t > 0:
        s = 0.5 / np.sqrt(t + 1.0)
        return np.array([(R[2, 1] - R[1, 2]) * s, (R[0, 2] - R[2, 0]) * s, (R[1, 0] - R[0, 1]) * s, 0.25 / s])
    i = int(np.argmax([R[0, 0], R[1, 1], R[2, 2]]))
    if i == 0:
        s = 2.0 * np.sqrt(1.0 + R[0, 0] - R[1, 1] - R[2, 2])
        return np.array([0.25 * s, (R[0, 1] + R[1, 0]) / s, (R[0, 2] + R[2, 0]) / s, (R[2, 1] - R[1, 2]) / s])
    if i == 1:
        s = 2.0 * np.sqrt(1.0 + R[1, 1] - R[0, 0] - R[2, 2])
        return np.array([(R[0, 1] + R[1, 0]) / s, 0.25 * s, (R[1, 2] + R[2, 1]) / s, (R[0, 2] - R[2, 0]) / s])
    s = 2.0 * np.sqrt(1.0 + R[2, 2] - R[0, 0] - R[1, 1])
    return np.array([(R[0, 2] + R[2, 0]) / s, (R[1, 2] + R[2, 1]) / s, 0.25 * s, (R[1, 0] - R[0, 1]) / s])


def patch(glb_path, lists):
    data = open(glb_path, 'rb').read()
    jlen = struct.unpack('<I', data[12:16])[0]
    j = json.loads(data[20:20 + jlen])
    boff = 20 + jlen
    blen = struct.unpack('<I', data[boff:boff + 4])[0]
    binbuf = bytearray(data[boff + 8:boff + 8 + blen])
    names = {n.get('name'): i for i, n in enumerate(j['nodes'])}
    done, missing = {}, []
    for name, mats in lists.items():
        ni = names.get(name)
        if ni is None or 'mesh' not in j['nodes'][ni]:
            missing.append(name)
            continue
        T, Q, S = [], [], []
        for m in mats:
            G = C @ np.array(m, dtype=np.float64) @ CI
            t = G[:3, 3]
            M3 = G[:3, :3]
            sc = np.linalg.norm(M3, axis=0)
            R = M3 / np.where(sc == 0, 1, sc)
            if np.linalg.det(R) < 0:
                sc[0] = -sc[0]
                R[:, 0] = -R[:, 0]
            q = quat_from_matrix(R)
            q = q / np.linalg.norm(q)
            T.append(t)
            Q.append(q)
            S.append(sc)
        acc = {}
        for key, arr, typ in (('TRANSLATION', T, 'VEC3'), ('ROTATION', Q, 'VEC4'), ('SCALE', S, 'VEC3')):
            a = np.asarray(arr, dtype=np.float32)
            while len(binbuf) % 4:
                binbuf.append(0)
            off = len(binbuf)
            binbuf += a.tobytes()
            j['bufferViews'].append({'buffer': 0, 'byteOffset': off, 'byteLength': a.nbytes})
            acc_def = {'bufferView': len(j['bufferViews']) - 1, 'componentType': 5126, 'count': len(a), 'type': typ}
            if key == 'TRANSLATION':
                acc_def['min'] = a.min(axis=0).tolist()
                acc_def['max'] = a.max(axis=0).tolist()
            j['accessors'].append(acc_def)
            acc[key] = len(j['accessors']) - 1
        j['nodes'][ni].setdefault('extensions', {})['EXT_mesh_gpu_instancing'] = {'attributes': acc}
        j['nodes'][ni].setdefault('extras', {})['nf_instances'] = len(mats)
        done[name] = len(mats)
    if done:
        j.setdefault('extensionsUsed', [])
        if 'EXT_mesh_gpu_instancing' not in j['extensionsUsed']:
            j['extensionsUsed'].append('EXT_mesh_gpu_instancing')
    while len(binbuf) % 4:
        binbuf.append(0)
    j['buffers'][0]['byteLength'] = len(binbuf)
    js = json.dumps(j, separators=(',', ':')).encode('utf-8')
    while len(js) % 4:
        js += b' '
    out = bytearray()
    out += struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(binbuf))
    out += struct.pack('<II', len(js), 0x4E4F534A) + js
    out += struct.pack('<II', len(binbuf), 0x004E4942) + binbuf
    open(glb_path, 'wb').write(out)
    return done, missing


if __name__ == '__main__':
    d, m = patch(sys.argv[1], json.load(open(sys.argv[2], encoding='utf-8')))
    print('instanced', d, 'missing', m)
