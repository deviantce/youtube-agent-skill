#!/bin/sh
# 스크립트가 도는지 한 번에 본다. 인터넷이 필요한 것은 맨 아래 두 줄뿐이다.   sh tests/smoke.sh [@채널핸들]
cd "$(dirname "$0")/.." || exit 1
echo "== yt-title";       python3 skills/yt-title/titlescore.py --file tests/samples/titles.txt | grep 점
echo "== yt-description"; python3 skills/yt-description/desclint.py tests/samples/description-shorts.txt --shorts | tail -1
python3 skills/yt-description/desclint.py tests/samples/description-broken.txt --duration 600 | tail -1
echo "== yt-script";      python3 skills/yt-script/pace.py tests/samples/script-shorts.txt --shorts | tail -1
echo "== yt-human";       python3 skills/yt-human/kolint.py tests/samples/ai-tone.txt | head -1
echo "== yt-analytics";   python3 skills/yt-analytics/readstats.py --views 1200 --median 400 --ctr 3.1 --ctr-usual 5.0 --avd 14 --length 31 --ret-usual 55 | tail -1
if [ -n "$1" ]; then echo "== yt-viral";  python3 skills/yt-viral/outliers.py "$1" | head -4; echo "== yt-audit"; python3 skills/yt-audit/audit.py "$1"; fi
