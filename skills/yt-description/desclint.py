#!/usr/bin/env python3
"""설명란 검사: 유튜브가 정해 둔 것(챕터, 해시태그, 길이)과 우리가 지키는 것(첫 두 줄, 링크 자리)을 본다.

  python3 desclint.py description.txt [--duration 초] [--shorts]

근거 (2026-11-27 유튜브 고객센터와 Data API 문서에서 확인):
  챕터: 첫 타임스탬프 00:00, 3개 이상, 오름차순, 챕터마다 10초 이상
  해시태그: 60개를 넘으면 전부 무시, 공백 없음, 제목 옆에는 3개까지 표시
  설명: API 문서 기준 5,000바이트, < 와 > 는 쓸 수 없음
"""
import sys, re

def ts(s):
    p = [int(x) for x in s.split(':')]
    return p[0] * 60 + p[1] if len(p) == 2 else p[0] * 3600 + p[1] * 60 + p[2]

def lint(text, duration=None, shorts=False):
    ok, warn, bad = [], [], []
    lines = text.split('\n'); body = [l for l in lines if l.strip()]
    nb = len(text.encode('utf-8'))
    (bad if nb > 5000 else ok).append('길이 %d자 · %d바이트 (한도 5,000바이트. 한글은 한 글자가 3바이트다)' % (len(text), nb))
    if '<' in text or '>' in text: bad.append('< 또는 > 가 들어 있다. 유튜브가 받지 않는다')
    if body:
        first = body[0]
        if len(first) > 70: warn.append('첫 줄이 %d자다. 「더보기」를 누르기 전에는 앞부분만 보인다. 무엇을 얻는지를 한 문장으로 줄인다' % len(first))
        else: ok.append('첫 줄 %d자: %s' % (len(first), first[:50]))
        if re.match(r'^(안녕하세요|구독|좋아요|이번 영상)', first): warn.append('첫 줄이 인사나 구독 요청이다. 내용으로 시작한다')
    links = re.findall(r'https?://\S+', text)
    if links:
        pos = next(i for i, l in enumerate(body) if 'http' in l)
        if shorts: warn.append('쇼츠 설명의 링크는 눌리지 않고 글자로만 보였다 (2026-11-27 우리 채널에서 확인). 고정 댓글에도 같은 주소를 단다')
        elif pos > 2: warn.append('첫 링크가 %d번째 줄에 있다. 접힌 설명 안이라 안 보일 수 있다. 위쪽 세 줄 안으로 올린다' % (pos + 1))
        else: ok.append('링크 %d개, 첫 링크는 %d번째 줄' % (len(links), pos + 1))
    stamps = [(m.group(1), l) for l in lines for m in [re.match(r'^\s*[-•·(\[]?\s*((?:\d{1,2}:)?\d{1,2}:\d{2})\b', l)] if m]
    if stamps:
        secs = [ts(s) for s, _ in stamps]
        if secs[0] != 0: bad.append('챕터의 첫 타임스탬프가 %s 다. 00:00 이어야 챕터가 생긴다' % stamps[0][0])
        if len(secs) < 3: bad.append('타임스탬프가 %d개다. 3개 이상이어야 한다' % len(secs))
        if secs != sorted(secs): bad.append('타임스탬프가 오름차순이 아니다')
        short = [stamps[i][0] for i in range(len(secs) - 1) if 0 <= secs[i + 1] - secs[i] < 10]
        if short: bad.append('10초보다 짧은 챕터가 있다: ' + ', '.join(short))
        if duration and secs and duration - secs[-1] < 10: bad.append('마지막 챕터가 영상 끝까지 10초가 안 된다')
        if duration and secs and secs[-1] > duration: bad.append('영상 길이(%d초)보다 뒤의 타임스탬프가 있다' % duration)
        if not [b for b in bad if '챕터' in b or '타임스탬프' in b]: ok.append('챕터 %d개, 규칙에 맞다' % len(secs))
    elif duration and duration >= 480 and not shorts: warn.append('8분이 넘는 영상인데 챕터가 없다')
    tags = re.findall(r'(?<![\w/])#[^\s#]+', text)
    if len(tags) > 60: bad.append('해시태그가 %d개다. 60개를 넘으면 유튜브가 전부 무시한다' % len(tags))
    elif len(tags) > 5: warn.append('해시태그가 %d개다. 제목 옆에는 3개까지만 뜬다. 5개 안팎으로 줄인다' % len(tags))
    elif tags: ok.append('해시태그 %d개: %s' % (len(tags), ' '.join(tags)))
    else: warn.append('해시태그가 없다. 주제 낱말 3개를 넣으면 제목 옆에 뜬다')
    return ok, warn, bad

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    dur = float(a[a.index('--duration') + 1]) if '--duration' in a else None
    ok, warn, bad = lint(open(a[0], encoding='utf-8').read().strip(), dur, '--shorts' in a)
    for tag, rows in (('통과', ok), ('고칠 것', warn), ('막힘', bad)):
        for r in rows: print('[%s] %s' % (tag, r))
    print('\n막힘 %d · 고칠 것 %d · 통과 %d' % (len(bad), len(warn), len(ok))); sys.exit(1 if bad else 0)
