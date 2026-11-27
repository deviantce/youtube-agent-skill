#!/usr/bin/env python3
"""썸네일 파일 검사. 파이썬 기본 기능만 쓴다. Pillow 가 깔려 있으면 작게 줄인 미리보기도 만든다.

  python3 thumbcheck.py thumb.jpg [--shorts] [--preview small.png]

근거 (2026-11-27 유튜브 고객센터 「맞춤 썸네일 추가하기」):
  형식 JPG, PNG · 영상은 16:9, 쇼츠는 9:16 · 권장 3840x2160 (쇼츠 2160x3840)
  최소 너비 640픽셀 (쇼츠는 최소 높이 640픽셀) · 50MB 까지
  16:9 썸네일을 단 세로 영상은 홈, 탐색, 구독 화면에서 자동으로 만든 4:5 그림으로 바뀐다
"""
import sys, os, struct

def size(path):
    with open(path, 'rb') as f:
        head = f.read(32)
        if head[:8] == b'\x89PNG\r\n\x1a\n': return 'PNG', *struct.unpack('>II', head[16:24])
        if head[:2] == b'\xff\xd8':
            f.seek(2)
            while True:
                b = f.read(1)
                while b and b != b'\xff': b = f.read(1)
                while b == b'\xff': b = f.read(1)
                if not b: break
                m = b[0]
                if m in (0xC0, 0xC1, 0xC2): f.read(3); h, w = struct.unpack('>HH', f.read(4)); return 'JPG', w, h
                f.seek(struct.unpack('>H', f.read(2))[0] - 2, 1)
    return None, 0, 0

def check(path, shorts=False):
    ok, warn, bad = [], [], []; kind, w, h = size(path); mb = os.path.getsize(path) / 1e6
    if not kind: return ok, warn, ['JPG 나 PNG 가 아니다']
    ok.append('%s %d×%d · %.2fMB' % (kind, w, h, mb))
    if mb > 50: bad.append('50MB 를 넘는다')
    want = 9 / 16 if shorts else 16 / 9; name = '9:16' if shorts else '16:9'
    if abs(w / h - want) > 0.02: bad.append('비율이 %s 이 아니다 (%.3f). %s' % (name, w / h, '쇼츠 썸네일은 세로로 만든다' if shorts else '영상 썸네일은 가로로 만든다'))
    else: ok.append('비율 ' + name)
    if (h if shorts else w) < 640: bad.append('%s 640픽셀보다 작다' % ('높이가' if shorts else '너비가'))
    elif (h if shorts else w) < 1280: warn.append('작다. 큰 화면에서 흐려진다. %s 이상으로 만든다' % ('1080×1920' if shorts else '1280×720'))
    elif (h if shorts else w) < 1920: warn.append('쓸 수는 있다. 유튜브 권장은 %s 다' % ('2160×3840' if shorts else '3840×2160'))
    return ok, warn, bad

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    ok, warn, bad = check(a[0], '--shorts' in a)
    if '--preview' in a:
        try:
            from PIL import Image
            im = Image.open(a[0]).convert('RGB'); out = a[a.index('--preview') + 1]; sizes = [(168, 94), (320, 180)] if '--shorts' not in a else [(105, 186), (180, 320)]
            sheet = Image.new('RGB', (sum(s[0] for s in sizes) + 30, max(s[1] for s in sizes) + 20), (24, 24, 24)); x = 10
            for s in sizes: sheet.paste(im.resize(s, Image.LANCZOS), (x, 10)); x += s[0] + 10
            sheet.save(out); ok.append('작게 본 그림: %s (목록에서 보이는 크기. 여기서 글자가 안 읽히면 글자를 줄이고 키운다)' % out)
        except ImportError: warn.append('Pillow 가 없어 미리보기를 만들지 못했다 (pip install pillow)')
    for tag, rows in (('통과', ok), ('고칠 것', warn), ('막힘', bad)):
        for r in rows: print('[%s] %s' % (tag, r))
    sys.exit(1 if bad else 0)
