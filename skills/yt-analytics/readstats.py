#!/usr/bin/env python3
"""올린 영상의 숫자를 우리 채널 평소 값과 견준다. 남의 평균과 견주지 않는다.

  python3 readstats.py --views 1200 --median 400 --ctr 3.1 --ctr-usual 5.0 --avd 14 --length 31 --ret-usual 55

  --views   이 영상 조회수            --median     채널 평소 조회수 (yt-viral 이 구해 준다)
  --ctr     노출 클릭률(%)            --ctr-usual  채널 평소 클릭률(%)
  --avd     평균 시청 지속 시간(초)   --length     영상 길이(초)      --ret-usual  채널 평소 평균 조회율(%)
스튜디오 → 콘텐츠 → 영상 → 분석에서 읽어 적는다. 없는 값은 빼도 된다. 쇼츠는 클릭률 대신 「시청함 대 스와이프함」을 --ctr 에 넣는다.
"""
import sys

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    g = lambda k: float(a[a.index(k) + 1]) if k in a else None
    views, med, ctr, ctru, avd, length, retu = (g(k) for k in ('--views', '--median', '--ctr', '--ctr-usual', '--avd', '--length', '--ret-usual'))
    out = []; low_click = low_hold = None
    if views is not None and med:
        m = views / med; out.append('조회수는 평소의 %.1f배다%s' % (m, ' (3배를 넘겼다. 무엇이 달랐는지 적어 둔다)' if m >= 3 else ' (평소보다 낮다)' if m < 0.7 else ''))
    if ctr is not None and ctru:
        r = ctr / ctru; low_click = r < 0.8; out.append('클릭률 %.1f%% · 평소의 %.0f%%' % (ctr, r * 100))
    if avd is not None and length:
        ret = avd / length * 100; out.append('평균 조회율 %.0f%% (평균 %.0f초 / %.0f초)' % (ret, avd, length))
        if retu: low_hold = ret / retu < 0.85; out.append('평소 조회율의 %.0f%%' % (ret / retu * 100))
    print('\n'.join(out) or '견줄 값이 없다')
    if low_click is None and low_hold is None: sys.exit(0)
    print()
    if low_click and low_hold: print('눌리지도 않고 오래 보지도 않았다. 주제부터 다시 본다. yt-viral 로 평소의 3배를 넘긴 영상의 주제와 견준다')
    elif low_click: print('눌리지 않았는데 들어온 사람은 봤다. 제목과 썸네일을 바꾼다 (yt-title, yt-thumbnail). 영상은 그대로 둔다')
    elif low_hold: print('눌렀는데 일찍 나갔다. 제목이 약속한 것이 첫 문장에 나오는지 본다 (yt-hook). 유지율 그래프에서 처음 꺾이는 초를 찾아 그 앞을 자른다')
    else: print('클릭도 유지도 평소만큼이다. 조회수가 낮다면 노출이 적은 것이니 올린 때와 주제를 본다')
