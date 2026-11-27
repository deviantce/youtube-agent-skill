#!/usr/bin/env python3
"""터진 영상 찾기: 조회수를 그 채널 평소 조회수(가운데 값)로 나눈 배수로 줄을 세운다.

  python3 outliers.py @handle1 @handle2 UCxxxx...          공개 RSS 로 최근 15개씩 읽는다 (키, 로그인 없음)
  python3 outliers.py --paste counts.txt                  직접 적은 값:  채널이름: 1.2만, 3400, 20.4만, ...
  옵션: --min 3 (배수 기준)  --json out.json  --shorts-only | --long-only

RSS 는 채널마다 최근 15개만 준다. 쇼츠와 긴 영상이 섞여 나오고, 주소가 /shorts/ 인 것을 쇼츠로 본다.
"""
import sys, re, json, statistics, urllib.request, xml.etree.ElementTree as ET

UA = {'User-Agent': 'Mozilla/5.0 (compatible; yt-viral/1.0)', 'Accept-Language': 'ko,en;q=0.8'}
NS = {'a': 'http://www.w3.org/2005/Atom', 'yt': 'http://www.youtube.com/xml/schemas/2015', 'm': 'http://search.yahoo.com/mrss/'}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r:
        return r.read().decode('utf-8', 'replace')


def channel_id(ref):
    ref = ref.strip()
    m = re.search(r'(UC[\w-]{22})', ref)
    if m: return m.group(1)
    if not ref.startswith('http'): ref = 'https://www.youtube.com/' + (ref if ref.startswith('@') else '@' + ref)
    html = get(ref)
    for pat in (r'<link rel="canonical" href="https://www\.youtube\.com/channel/(UC[\w-]{22})"', r'"externalId":"(UC[\w-]{22})"', r'"channelId":"(UC[\w-]{22})"'):
        m = re.search(pat, html)
        if m: return m.group(1)
    raise ValueError('채널 ID 를 찾지 못했다: ' + ref)


def feed(cid):
    root = ET.fromstring(get('https://www.youtube.com/feeds/videos.xml?channel_id=' + cid))
    name = (root.findtext('a:title', '', NS) or cid).strip(); rows = []
    for e in root.findall('a:entry', NS):
        link = e.find('a:link', NS).get('href'); st = e.find('m:group/m:community/m:statistics', NS)
        rows.append({'title': e.findtext('a:title', '', NS), 'url': link, 'short': '/shorts/' in link, 'published': e.findtext('a:published', '', NS)[:10], 'views': int(st.get('views')) if st is not None else 0})
    return name, rows


def num(s):
    s = s.strip().replace(',', '').replace('회', '')
    m = re.match(r'^([\d.]+)\s*(만|천|억|k|K|m|M)?$', s)
    if not m: raise ValueError('숫자로 읽지 못했다: ' + s)
    return int(float(m.group(1)) * {'만': 1e4, '천': 1e3, '억': 1e8, 'k': 1e3, 'K': 1e3, 'm': 1e6, 'M': 1e6, None: 1}[m.group(2)])


def fmt(n):
    return ('%.1f만' % (n / 1e4)).replace('.0만', '만') if n >= 10000 else format(n, ',')


def main(a):
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    floor = float(opt('--min', 3)); chans = []
    if '--paste' in a:
        for line in open(opt('--paste'), encoding='utf-8'):
            if ':' not in line or line.strip().startswith('#'): continue
            name, vals = line.split(':', 1)
            chans.append((name.strip(), [{'title': '(%d번째)' % (i + 1), 'url': '', 'short': False, 'published': '', 'views': num(v)} for i, v in enumerate(x for x in vals.split(',') if x.strip())]))
    else:
        skip = {opt(k) for k in ('--min', '--json')}
        for ref in [x for x in a if not x.startswith('--') and x not in skip]:
            try: chans.append(feed(channel_id(ref)))
            except Exception as e: print('  건너뜀 %s: %s' % (ref, str(e)[:80]), file=sys.stderr)
    out = []; hits = []
    for name, rows in chans:
        if '--shorts-only' in a: rows = [r for r in rows if r['short']]
        if '--long-only' in a: rows = [r for r in rows if not r['short']]
        if len(rows) < 4: print('  %s: 영상이 %d개뿐이라 가운데 값을 믿기 어렵다' % (name, len(rows)), file=sys.stderr)
        if not rows: continue
        med = statistics.median(r['views'] for r in rows) or 1
        for r in rows: r['multiple'] = round(r['views'] / med, 1); r['channel'] = name
        top = max(rows, key=lambda r: r['multiple'])
        out.append({'channel': name, 'videos': len(rows), 'median': int(med), 'top_views': top['views'], 'top_multiple': top['multiple'], 'over': sum(r['multiple'] >= floor for r in rows)})
        hits += [r for r in rows if r['multiple'] >= floor]
    out.sort(key=lambda c: -c['top_multiple']); hits.sort(key=lambda r: -r['multiple'])
    print('채널 %d곳 · 영상 %d개 · %g배를 넘긴 것 %d개\n' % (len(out), sum(c['videos'] for c in out), floor, len(hits)))
    print('%-22s %5s %10s %10s %7s %4s' % ('채널', '영상', '평소', '가장 높음', '배수', '넘김'))
    for c in out: print('%-22s %5d %10s %10s %6.1f배 %4d' % (c['channel'][:22], c['videos'], fmt(c['median']), fmt(c['top_views']), c['top_multiple'], c['over']))
    if hits:
        print('\n%g배를 넘긴 영상' % floor)
        for r in hits[:30]: print('  %5.1f배 %9s  %s %s | %s' % (r['multiple'], fmt(r['views']), '쇼츠' if r['short'] else '영상', r['published'], (r['channel'] + ' · ' + r['title'])[:70]))
    if opt('--json'): json.dump({'floor': floor, 'channels': out, 'hits': hits}, open(opt('--json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    main(sys.argv[1:])
