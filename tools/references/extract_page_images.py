# STEP 05-C+: 스캔 PDF의 쪽 이미지를 꺼낸다 (개발 도구, 수업 범위 밖). 결과는 references/ 안(비공개)에만 둔다.
# 사용: python tools/references/extract_page_images.py <references/ 기준 PDF 경로> <쪽 범위 예: 1-25> [최대 폭 px]
import io
import os
import sys

from pypdf import PdfReader

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def main():
    rel, rng = sys.argv[1], sys.argv[2]
    max_w = int(sys.argv[3]) if len(sys.argv) > 3 else 1400
    a, b = (int(x) for x in rng.split('-')) if '-' in rng else (int(rng), int(rng))
    src = os.path.join(ROOT, 'references', rel)
    stem = rel.replace('/', '__').replace('\\', '__')[:-4]
    out = os.path.join(ROOT, 'references', 'nursing', 'analysis', 'pageimg', stem)
    os.makedirs(out, exist_ok=True)
    rd = PdfReader(src)
    try:
        from PIL import Image
    except ImportError:
        Image = None
    for p in range(a, min(b, len(rd.pages)) + 1):
        imgs = list(rd.pages[p - 1].images)
        if not imgs:
            print(f'p{p}: 이미지 없음')
            continue
        big = max(imgs, key=lambda im: len(im.data))
        path = os.path.join(out, f'p{p:04d}.jpg')
        if Image:
            im = Image.open(io.BytesIO(big.data)).convert('RGB')
            if im.width > max_w:
                im = im.resize((max_w, int(im.height * max_w / im.width)))
            im.save(path, quality=80)
        else:
            open(path, 'wb').write(big.data)
        print(f'p{p}: {path} ({len(imgs)} images)')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
