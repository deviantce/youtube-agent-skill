#!/usr/bin/env python3
"""한국어 글에서 AI가 쓴 티가 나는 자리를 줄 번호와 함께 짚는다. 고쳐 쓰는 것은 사람이나 Claude 가 한다.

  python3 kolint.py 글.txt [--json]       제목, 대본, 설명란, 고정 댓글 어디에나 쓴다
"""
import sys, re, json

RULES = [
    ('번역투', r'에 대해(서)?|를 통해|을 통해|에 있어(서)?|하는 것이 가능|할 수 있습니다|가지고 있(어요|습니다)|로 인해|에 의해', '뜻을 직접 말한다. 「~에 대해 알아봐요」 → 「~를 봐요」, 「~를 통해」 → 「~로」'),
    ('예고하는 문장', r'알아보(겠습니다|도록 하겠습니다|ㄹ게요|겠어요)|알아볼게요|살펴보(겠습니다|ㄹ게요)|살펴볼게요|정리해 드리겠습니다|소개해 드리겠습니다|시작하겠습니다|말씀드리겠습니다', '예고를 지우고 바로 내용을 말한다'),
    ('뒤집어 말하기', r'[가-힣]+(이|가) 아니라 [가-힣]+|뿐만 아니라|단순히 [^.]{0,20} 아닌', '「A가 아니라 B」는 B만 말한다'),
    ('홍보어', r'혁신(적)?|획기적|게임 ?체인저|놀라운|강력한|완벽한|압도적|차원이 다른|한 차원|극대화|최적화된|손쉽게|다양한|효과적(으로)?', '무엇이 얼마나 그런지 숫자로 바꾼다'),
    ('맺음말 버릇', r'결론적으로|요약하자면|마지막으로,|종합하면|이상으로|도움이 되셨(길|다면)|함께라면', '끝은 할 일 하나로 맺는다'),
    ('이음표와 화살표', r'—|–|→', '줄표와 화살표 대신 문장을 끊는다'),
    ('라벨 뒤 쌍점', r'^(핵심|결론|요약|포인트|팁|주의|참고)\s*[:：]', '라벨을 지우고 문장으로 쓴다'),
    ('이모지 머리표', r'^\s*[\U0001F300-\U0001FAFF☀-➿✅🚀💡]', '줄머리 이모지를 뺀다'),
]

def lint(text):
    hits = []; lines = text.split('\n')
    for i, line in enumerate(lines, 1):
        for name, pat, fix in RULES:
            for m in re.finditer(pat, line):
                hits.append({'line': i, 'rule': name, 'found': m.group(0), 'fix': fix})
    sents = [s for s in re.split(r'(?<=[.!?요다])\s+', text.replace('\n', ' ')) if s.strip()]
    hap = sum(bool(re.search(r'(습니다|입니다|합니다)[.!?]?$', s.strip())) for s in sents); yo = sum(bool(re.search(r'요[.!?]?$', s.strip())) for s in sents)
    if hap and yo and min(hap, yo) / max(hap, yo) > 0.25: hits.append({'line': 0, 'rule': '말끝이 섞임', 'found': '합니다체 %d문장, 해요체 %d문장' % (hap, yo), 'fix': '한 가지로 맞춘다'})
    ends = [re.sub(r'[.!?]$', '', s.strip())[-3:] for s in sents]
    for i in range(len(ends) - 2):
        if ends[i] == ends[i + 1] == ends[i + 2] and len(ends[i]) == 3: hits.append({'line': 0, 'rule': '같은 끝말 세 번', 'found': '「…%s」가 세 문장 이어진다' % ends[i], 'fix': '가운데 문장의 끝을 바꾼다 (~거든요, ~는데요, 명사에서 끊기)'}); break
    for m in re.finditer(r'[가-힣A-Za-z]+, [가-힣A-Za-z]+,? (그리고 )?[가-힣A-Za-z]+(을|를|이|가|은|는|도|의|에서)?', text):
        if m.group(0).count(',') >= 2 or '그리고' in m.group(0): hits.append({'line': text[:m.start()].count('\n') + 1, 'rule': '셋씩 묶기', 'found': m.group(0)[:30], 'fix': '내용이 둘이면 둘만 쓴다. 셋이 꼭 필요한지 본다'}); break
    score = max(0, 100 - 7 * len(hits))
    return {'score': score, 'sentences': len(sents), 'hits': hits}

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    r = lint(open(a[0], encoding='utf-8').read())
    if '--json' in a: print(json.dumps(r, ensure_ascii=False, indent=1)); sys.exit(0)
    print('%d점 · 문장 %d개 · 짚인 곳 %d군데' % (r['score'], r['sentences'], len(r['hits'])))
    for h in r['hits']: print('  %s [%s] 「%s」 → %s' % ('%3d줄' % h['line'] if h['line'] else ' 전체', h['rule'], h['found'], h['fix']))
