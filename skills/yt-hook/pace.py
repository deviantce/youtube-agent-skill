#!/usr/bin/env python3
"""대본을 읽는 데 걸리는 시간을 줄마다 어림한다. 한 줄이 한 문장이다.

  python3 pace.py script.txt [--rate 7.0] [--shorts | --long]

--shorts: 첫 문장 4초, 전체 60초를 넘기면 알린다 (초당 7음절로 셈. 우리가 센 한국어 정보 릴스의 가운데 값이 7.4였다)
--long:   도입(첫 빈 줄까지)이 15초를 넘기면 알린다 (초당 5.5음절로 셈)
숫자는 읽는 대로 한글로 적어 넣어야 맞다 (396 → 삼백구십육).
"""
import sys, re

def syl(s):
    return len(re.findall(r'[가-힣]', s)) + 0.5 * len(re.findall(r'[A-Za-z]', s)) + 2.5 * len(re.findall(r'\d+', s))

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    long_ = '--long' in a; rate = float(a[a.index('--rate') + 1]) if '--rate' in a else (5.5 if long_ else 7.0)
    raw = open(a[0], encoding='utf-8').read().split('\n'); t = 0; first = None; intro = None; notes = []
    for i, line in enumerate(raw, 1):
        s = line.strip()
        if not s:
            if intro is None and t > 0: intro = t
            continue
        if s.startswith('#'): continue
        sec = max(0.3, syl(s) / rate); t0 = t; t += sec + 0.12
        if first is None: first = sec
        mark = '  ← 4초가 넘는다. 화면이 한 번은 바뀌어야 한다' if sec > 4 else ''
        print('%5.1f~%5.1f초  %4.1f초  %s%s' % (t0, t, sec, s[:44], mark))
    print('\n전체 %.1f초 · 초당 %.1f음절로 셈 · 첫 문장 %.1f초' % (t, rate, first or 0))
    if not long_:
        if first and first > 4: notes.append('첫 문장이 4초를 넘는다. 낱말을 뺀다')
        if t > 60: notes.append('60초를 넘는다. 쇼츠는 3분까지 되지만 30~45초에 맞추는 편이 낫다')
    else:
        if intro and intro > 15: notes.append('도입이 %.0f초다. 15초 안에 무엇을 보여 줄지 말하고 들어간다' % intro)
    for n in notes: print('- ' + n)
    sys.exit(1 if notes else 0)
