#!/usr/bin/env python3
"""쇼츠로 올리기 전 파일 검사. ffprobe 가 있어야 한다 (ffmpeg 에 들어 있다).

  python3 shortcheck.py video.mp4 [--title "제목"]

근거 (2026-11-27 유튜브 고객센터): 가로세로 비율이 정사각형이거나 세로이고 길이가 3분 이내면 쇼츠로 분류된다.
"""
import sys, json, subprocess, os

def probe(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-print_format', 'json', '-show_format', '-show_streams', path], capture_output=True, text=True)
    if r.returncode: sys.exit('ffprobe 가 읽지 못했다: ' + r.stderr[:200])
    return json.loads(r.stdout)

def check(path, title=None):
    d = probe(path); v = next((s for s in d['streams'] if s['codec_type'] == 'video'), None); au = next((s for s in d['streams'] if s['codec_type'] == 'audio'), None)
    ok, warn, bad = [], [], []
    if not v: return ok, warn, ['영상 줄기가 없다']
    w, h = v['width'], v['height']; rot = int((v.get('tags') or {}).get('rotate', 0) or 0)
    if rot in (90, 270): w, h = h, w
    dur = float(d['format']['duration']); num, den = (v.get('avg_frame_rate') or '0/1').split('/'); fps = float(num) / float(den or 1) if float(den or 1) else 0
    (ok if dur <= 180 else bad).append('길이 %.1f초 (쇼츠는 3분 이내)' % dur)
    if w > h: bad.append('%d×%d 가로 영상이다. 쇼츠가 아니라 일반 영상으로 올라간다' % (w, h))
    elif w == h: ok.append('%d×%d 정사각형. 쇼츠로 분류되지만 위아래가 빈다' % (w, h))
    else:
        ok.append('%d×%d 세로' % (w, h))
        if abs(w / h - 9 / 16) > 0.01: warn.append('9:16 이 아니다 (%.3f). 쇼츠 화면에서 옆이나 위아래가 빈다' % (w / h))
        if h < 1920: warn.append('세로 %d픽셀이다. 1080×1920 으로 내보내면 선명하다' % h)
    if fps and (fps < 23.5 or fps > 60.5): warn.append('초당 %.2f장이다' % fps)
    else: ok.append('초당 %.0f장 · %s' % (fps, v.get('codec_name')))
    if au: ok.append('소리 %s %sHz' % (au.get('codec_name'), au.get('sample_rate')))
    else: warn.append('소리가 없다')
    mb = os.path.getsize(path) / 1e6; ok.append('파일 %.1fMB' % mb)
    if dur < 8: warn.append('8초보다 짧다. 말 한 문장이 다 들어가는지 본다')
    if title is not None:
        (bad if len(title) > 100 else ok).append('제목 %d자 (한도 100자)' % len(title))
    return ok, warn, bad

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    ok, warn, bad = check(a[0], a[a.index('--title') + 1] if '--title' in a else None)
    for tag, rows in (('통과', ok), ('고칠 것', warn), ('막힘', bad)):
        for r in rows: print('[%s] %s' % (tag, r))
    print('\n올리기 전에 사람이 볼 것: AI 음성이나 실제처럼 보이는 AI 화면이 들어갔으면 스튜디오의 「AI 사용」에 「예」, 시청자층 「아동용이 아닙니다」, 설명의 링크는 고정 댓글에도.')
    sys.exit(1 if bad else 0)
