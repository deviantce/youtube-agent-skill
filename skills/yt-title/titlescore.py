#!/usr/bin/env python3
"""제목 점수: 다섯 가지를 20점씩 본다. 어림 규칙이라 사람의 판단을 대신하지 못한다.

  python3 titlescore.py "제목" ["제목2" ...] [--keyword 핵심낱말] [--json]
  python3 titlescore.py --file titles.txt

1 길이   2 핵심 낱말이 앞에 있나   3 숫자나 고유한 이름   4 얻는 것이 보이나   5 군더더기
"""
import sys, re, json

FILLER_START = ('안녕하세요', '오늘은', '이번 영상', '이번에는', '여러분', '드디어', '[', '(', '【')
PAYOFF = ('하는 법', '방법', '정리', '총정리', '비교', '후기', '써 봤', '써봤', '해 봤', '해봤', '차이', '이유', '설정', '세팅', '순서', '끝', '무료', '만에', '없이', '?', 'vs', 'VS', '해 주는', '해주는', '나왔', '풀렸', '바꿨', '줄였', '늘렸')
HYPE = ('충격', '소름', '역대급', '레전드', '실화', '대박', '경악', '난리')


def score(title, keyword=None):
    t = title.strip(); n = len(t); notes = []; s = {}
    if n > 100: s['길이'] = 0; notes.append('100자를 넘는다. 유튜브가 받지 않는다 (지금 %d자)' % n)
    elif 15 <= n <= 40: s['길이'] = 20
    elif 41 <= n <= 60: s['길이'] = 12; notes.append('%d자다. 휴대폰 목록에서는 뒤가 잘린다. 40자 안으로 줄여 본다' % n)
    elif n > 60: s['길이'] = 5; notes.append('%d자다. 앞 40자만 보인다고 생각하고 다시 쓴다' % n)
    elif 8 <= n < 15: s['길이'] = 14; notes.append('%d자로 짧다. 무엇을 얻는지 한 마디 더 붙일 자리가 있다' % n)
    else: s['길이'] = 5; notes.append('%d자다. 무슨 영상인지 알 수 없다' % n)
    head = t[:15]
    if keyword:
        i = t.find(keyword)
        if 0 <= i <= 12: s['앞머리'] = 20
        elif i > 12: s['앞머리'] = 10; notes.append('「%s」가 %d번째 글자에서야 나온다. 앞 12자 안으로 당긴다' % (keyword, i + 1))
        else: s['앞머리'] = 0; notes.append('핵심 낱말 「%s」가 제목에 없다' % keyword)
    elif t.startswith(FILLER_START): s['앞머리'] = 6; notes.append('인사나 꺾쇠로 시작한다. 첫 15자(「%s」)에 내용이 없다' % head)
    else: s['앞머리'] = 16
    if re.search(r'\d', t): s['숫자·이름'] = 20
    elif re.search(r'[A-Z][A-Za-z0-9.+-]{1,}', t): s['숫자·이름'] = 14; notes.append('고유한 이름은 있다. 숫자(개수, 기간, 값)를 하나 넣을 수 있는지 본다')
    else: s['숫자·이름'] = 6; notes.append('숫자도 고유한 이름도 없다. 누구의 무엇인지 흐릿하다')
    if any(p in t for p in PAYOFF) or re.search(r'법(\s|$)', t): s['얻는 것'] = 20
    else: s['얻는 것'] = 8; notes.append('보고 나면 무엇을 얻는지가 제목에 없다 (방법, 비교, 정리, 결과 가운데 하나)')
    pen = 0
    hype = [h for h in HYPE if h in t]
    if hype: pen += 6 * len(hype); notes.append('과장 낱말: ' + ', '.join(hype))
    if re.search(r'[!?]{2,}', t): pen += 5; notes.append('느낌표나 물음표를 겹쳐 썼다')
    tags = t.count('#')
    if tags > 1: pen += 4 * (tags - 1); notes.append('제목에 해시태그가 %d개다. 설명란으로 옮긴다' % tags)
    emo = len(re.findall(r'[\U0001F300-\U0001FAFF☀-➿]', t))
    if emo > 1: pen += 3 * (emo - 1); notes.append('이모지가 %d개다' % emo)
    if '<' in t or '>' in t: pen += 20; notes.append('< 와 > 는 제목에 쓸 수 없다')
    s['군더더기'] = max(0, 20 - pen)
    return {'title': t, 'chars': n, 'score': sum(s.values()), 'parts': s, 'notes': notes}


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    kw = a[a.index('--keyword') + 1] if '--keyword' in a else None
    titles = [l.strip() for l in open(a[a.index('--file') + 1], encoding='utf-8') if l.strip()] if '--file' in a else [x for i, x in enumerate(a) if not x.startswith('--') and (i == 0 or a[i - 1] != '--keyword')]
    res = sorted((score(t, kw) for t in titles), key=lambda r: -r['score'])
    if '--json' in a: print(json.dumps(res, ensure_ascii=False, indent=1)); sys.exit(0)
    for r in res:
        print('%3d점  %s  (%d자)' % (r['score'], r['title'], r['chars'])); print('       ' + ' · '.join('%s %d' % kv for kv in r['parts'].items()))
        for n in r['notes']: print('       - ' + n)
