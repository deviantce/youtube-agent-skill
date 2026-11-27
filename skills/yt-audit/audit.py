#!/usr/bin/env python3
"""채널 점검: 공개된 것만 읽어 100점으로 매긴다. 키도 로그인도 없다. 어림 점수다.

  python3 audit.py @handle | UCxxxx | 채널주소 [--json]

읽는 것: 채널 첫 화면(이름, 소개, 키워드)과 공개 RSS(최근 15개의 제목, 올린 날, 조회수).
매기는 것: 최근성 20 · 꾸준함 20 · 제목 20 · 터지는 힘 20 · 채널 얼굴 20
"""
import sys, re, json, statistics, datetime, urllib.request, xml.etree.ElementTree as ET

UA = {'User-Agent': 'Mozilla/5.0 (compatible; yt-audit/1.0)', 'Accept-Language': 'ko,en;q=0.8'}
NS = {'a': 'http://www.w3.org/2005/Atom', 'm': 'http://search.yahoo.com/mrss/'}
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=20).read().decode('utf-8', 'replace')

def audit(ref):
    url = ref if ref.startswith('http') else 'https://www.youtube.com/' + ('channel/' + ref if ref.startswith('UC') else ref if ref.startswith('@') else '@' + ref)
    html = get(url); cid = (re.search(r'"externalId":"(UC[\w-]{22})"', html) or re.search(r'channel/(UC[\w-]{22})', html)).group(1)
    desc = (re.search(r'<meta name="description" content="([^"]*)"', html) or [None, ''])[1]; kw = (re.search(r'<meta name="keywords" content="([^"]*)"', html) or [None, ''])[1]
    root = ET.fromstring(get('https://www.youtube.com/feeds/videos.xml?channel_id=' + cid)); name = root.findtext('a:title', '', NS); vids = []
    for e in root.findall('a:entry', NS):
        st = e.find('m:group/m:community/m:statistics', NS); vids.append({'title': e.findtext('a:title', '', NS), 'date': datetime.date.fromisoformat(e.findtext('a:published', '', NS)[:10]), 'views': int(st.get('views')) if st is not None else 0, 'short': '/shorts/' in e.find('a:link', NS).get('href')})
    parts, notes = {}, []; today = datetime.date.today()
    if not vids: return {'channel': name, 'score': 0, 'parts': {}, 'notes': ['공개된 영상이 없다']}
    since = (today - vids[0]['date']).days
    parts['최근성'] = 20 if since <= 7 else 14 if since <= 14 else 8 if since <= 30 else 2
    if since > 7: notes.append('마지막으로 올린 지 %d일이 됐다' % since)
    gaps = [(vids[i]['date'] - vids[i + 1]['date']).days for i in range(len(vids) - 1)]
    if gaps:
        g = statistics.median(gaps); parts['꾸준함'] = 20 if g <= 4 else 14 if g <= 8 else 8 if g <= 15 else 3
        if max(gaps) > max(14, 4 * max(g, 1)): parts['꾸준함'] = max(3, parts['꾸준함'] - 4); notes.append('올린 간격이 들쭉날쭉하다 (가운데 값 %g일, 가장 긴 쉼 %d일)' % (g, max(gaps)))
        elif g > 8: notes.append('올리는 간격의 가운데 값이 %g일이다' % g)
    else: parts['꾸준함'] = 3; notes.append('영상이 하나뿐이다')
    lens = [len(v['title']) for v in vids]; fit = sum(8 <= n <= 40 for n in lens) / len(vids); digit = sum(bool(re.search(r'\d', v['title'])) for v in vids) / len(vids)
    parts['제목'] = round(12 * fit + 8 * min(1, digit / 0.4))
    if fit < 0.7: notes.append('제목 %d개 가운데 %d개가 40자를 넘거나 8자보다 짧다' % (len(vids), round((1 - fit) * len(vids))))
    if digit < 0.2: notes.append('숫자가 든 제목이 %s' % ('하나도 없다' if digit == 0 else '%d개뿐이다' % round(digit * len(vids))))
    med = statistics.median(v['views'] for v in vids) or 1; top = max(v['views'] for v in vids) / med
    parts['터지는 힘'] = (20 if top >= 5 else 14 if top >= 3 else 9 if top >= 2 else 4) if len(vids) >= 5 else 4
    if len(vids) < 5: notes.append('영상이 %d개라 평소 조회수를 말하기 이르다' % len(vids))
    elif top < 3: notes.append('최근 %d개 가운데 평소의 3배를 넘긴 것이 없다 (가장 높은 것이 %.1f배)' % (len(vids), top))
    face = 0
    if len(desc) >= 40: face += 12
    elif desc: face += 6; notes.append('채널 소개가 %d자다. 누구에게 무엇을 올리는지 두 문장으로 쓴다' % len(desc))
    else: notes.append('채널 소개가 비어 있다')
    if kw.strip(): face += 8
    else: notes.append('채널 키워드가 없다 (스튜디오 → 설정 → 채널 → 기본 정보)')
    parts['채널 얼굴'] = face
    return {'channel': name, 'id': cid, 'videos': len(vids), 'shorts': sum(v['short'] for v in vids), 'median_views': int(med), 'top_multiple': round(top, 1), 'score': sum(parts.values()), 'parts': parts, 'notes': notes}

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    r = audit(a[0])
    if '--json' in a: print(json.dumps(r, ensure_ascii=False, indent=1)); sys.exit(0)
    print('%s  %d점 / 100' % (r['channel'], r['score'])); print('  ' + ' · '.join('%s %d' % kv for kv in r['parts'].items()))
    if r.get('videos'): print('  최근 %d개 (쇼츠 %d) · 평소 조회수 %s · 가장 높은 것 %.1f배' % (r['videos'], r['shorts'], format(r['median_views'], ','), r['top_multiple']))
    for n in r['notes']: print('  - ' + n)
