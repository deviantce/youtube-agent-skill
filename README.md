# youtube-agent-skill

유튜브 채널을 굴리는 Claude 스킬 13개입니다. 무료이고 MIT 라이선스입니다. 가입도 API 키도 필요 없습니다.

터진 영상을 찾고, 제목에 점수를 매기고, 설명란과 쇼츠 파일이 유튜브 규칙에 맞는지 검사합니다. 글과 검사까지만 하고 올리는 것은 사람이 합니다.

이름과 짜임새는 인스타그램용 [instagram-agent-skill](https://github.com/Jakeschincariol/instagram-agent-skill)에서 따왔습니다. 내용은 유튜브에 맞춰 한국어로 새로 썼습니다.

## 받는 법

Claude에 아래 두 줄을 붙여 넣습니다.

```
https://github.com/deviantce/youtube-agent-skill

이 스킬을 설치하고 /yt-viral 이 되는지 확인해 줘.
```

직접 깔려면 Claude Code에서 이렇게 합니다.

```bash
git clone https://github.com/deviantce/youtube-agent-skill
mkdir -p ~/.claude/skills && cp -r youtube-agent-skill/skills/yt-* ~/.claude/skills/
```

플러그인으로 받을 수도 있습니다.

```
/plugin marketplace add deviantce/youtube-agent-skill
/plugin install youtube-agent@youtube-agent-skill
```

스크립트는 파이썬 3 기본 기능만 씁니다. `yt-shorts`는 ffprobe(ffmpeg에 들어 있음)가 있어야 하고, `yt-thumbnail`의 작은 미리보기는 Pillow가 있을 때만 만듭니다.

## 들어 있는 것

| 스킬 | 하는 일 | 딸린 스크립트 |
|---|---|---|
| `yt-viral` | 조회수를 그 채널 평소 조회수로 나눈 배수로 터진 영상을 찾는다 | `outliers.py` |
| `yt-title` | 꼴이 다른 제목 세 개를 쓰고 다섯 기준으로 점수를 매긴다. 제목 꼴 16개 | `titlescore.py` `titles.json` |
| `yt-hook` | 첫 문장을 쓰고 4초(쇼츠)나 15초(긴 영상) 안에 끝나는지 잰다 | `pace.py` |
| `yt-script` | 쇼츠와 긴 영상의 대본 뼈대, 줄마다 읽는 시간 | `pace.py` |
| `yt-description` | 설명란을 쓰고 챕터, 해시태그, 길이 규칙을 검사한다 | `desclint.py` |
| `yt-thumbnail` | 썸네일에 적을 말을 정하고 규격과 작게 본 모습을 검사한다 | `thumbcheck.py` |
| `yt-shorts` | 쇼츠로 올라가는 파일인지 검사하고 스튜디오에서 채울 칸을 알려 준다 | `shortcheck.py` |
| `yt-audit` | 채널을 공개된 것만 읽어 100점으로 점검한다 | `audit.py` |
| `yt-plan` | 조사 결과와 직접 해 본 일로 한 주 세 편을 잡는다 | |
| `yt-comment` | 고정 댓글과 답글 초안 | |
| `yt-human` | 한국어 글에서 AI가 쓴 티가 나는 자리를 짚고 고쳐 쓴다 | `kolint.py` |
| `yt-repurpose` | 릴스, 쇼츠, 긴 영상 사이에서 옮길 때 바꿀 것 | |
| `yt-analytics` | 올린 영상의 숫자를 채널 평소 값과 견줘 바꿀 것 하나를 정한다 | `readstats.py` |

## 바로 써 보기

스킬을 깔지 않아도 스크립트는 그대로 돕니다.

```bash
python3 skills/yt-viral/outliers.py @채널1 @채널2 @채널3
python3 skills/yt-title/titlescore.py "제목 후보 1" "제목 후보 2"
python3 skills/yt-description/desclint.py 설명.txt --duration 612
python3 skills/yt-shorts/shortcheck.py video.mp4
python3 skills/yt-audit/audit.py @내채널
sh tests/smoke.sh @내채널          # 전부 한 번에
```

## 직접 돌려 본 값

2026년 11월 27일에 이 저장소의 스크립트로 돌린 결과입니다. 조회수는 그날 저녁의 값입니다.

**터진 영상 찾기.** 한국어 기술, 비즈니스 채널 10곳의 최근 영상 150개를 읽었습니다. 평소의 3배를 넘긴 영상은 11개였고 다섯 채널에서 나왔습니다. 가장 높은 것은 17.6배였습니다. 평소 조회수가 가장 높은 네 채널(34만~81만 회)에서는 3배를 넘긴 영상이 하나도 없었습니다.

| 채널 | 평소 조회수 | 가장 높은 조회수 | 배수 | 3배를 넘긴 수 |
|---|---|---|---|---|
| A | 1.3만 | 22.4만 | 17.6배 | 4 |
| B | 1.2만 | 7.9만 | 6.6배 | 2 |
| C | 2,222 | 1.4만 | 6.4배 | 2 |
| H | 60.8만 | 159.1만 | 2.6배 | 0 |
| J | 44.2만 | 77.8만 | 1.8배 | 0 |

**우리 채널과 우리 영상.** 영상이 두 개뿐인 새 채널입니다.

- 채널 점검 70점. 소개가 13자이고, 영상이 두 개라 평소 조회수를 말하기 이르다고 나왔습니다
- 올린 쇼츠 두 편의 제목은 90점과 82점. 일부러 쓴 「안녕하세요 오늘은 AI에 대해 알아보겠습니다!!」는 63점
- 쇼츠 설명란은 막힘 없이 통과했고 「쇼츠 설명의 주소는 눌리지 않는다」가 한 줄 나왔습니다
- 29.1초짜리 1080×1920 파일은 쇼츠 검사를 통과했습니다
- 표지 그림은 쇼츠용(9:16)으로는 통과, 일반 영상용으로 넣으면 비율에서 막혔습니다
- 대본 12문장은 초당 7음절로 30.7초가 나왔습니다. 실제 낭독은 29.1초였습니다
- 일부러 AI 말투로 쓴 네 줄에서 13군데가 짚였습니다. 우리가 올린 설명란에서는 짚인 곳이 없었습니다

`yt-analytics`는 계산이 맞는지만 봤습니다. 채널에 견줄 평소 값이 아직 없어서입니다.

## 숫자의 근거

2026년 11월 27일에 아래 문서에서 확인했습니다. 유튜브가 바꾸면 스크립트 위쪽의 값을 고치면 됩니다.

| 무엇 | 값 | 어디 |
|---|---|---|
| 쇼츠로 분류되는 영상 | 정사각형이나 세로, 3분 이내 | [유튜브 고객센터](https://support.google.com/youtube/answer/15424877?hl=ko) |
| 챕터 | 첫 타임스탬프 00:00, 3개 이상, 오름차순, 각 10초 이상 | [유튜브 고객센터](https://support.google.com/youtube/answer/9884579?hl=ko) |
| 해시태그 | 60개를 넘으면 전부 무시, 제목 옆에 3개까지 | [유튜브 고객센터](https://support.google.com/youtube/answer/6390658?hl=ko) |
| 썸네일 | JPG·PNG, 50MB, 영상 16:9·쇼츠 9:16, 권장 3840×2160, 최소 너비 640픽셀 | [유튜브 고객센터](https://support.google.com/youtube/answer/72431?hl=ko) |
| 제목과 설명 길이 | 제목 100자, 설명 5,000바이트 | [YouTube Data API](https://developers.google.com/youtube/v3/docs/videos) |
| AI 사용 공개 | 실제와 분간이 어려운 AI 콘텐츠는 공개 | [유튜브 고객센터](https://support.google.com/youtube/answer/14328491?hl=ko) |

「쇼츠 설명의 주소는 눌리지 않는다」와 「파일을 고르면 초안이 바로 생긴다」는 문서가 아니라 우리가 올리면서 본 것입니다.

## 하지 않는 것

- 올리지 않습니다. 댓글도 달지 않습니다. 초안과 검사 결과만 냅니다
- 로그인하지 않습니다. 공개 RSS(`youtube.com/feeds/videos.xml`)와 채널 첫 화면만 읽습니다
- 조회수 규칙이나 점수는 어림입니다. 제목 점수는 낱말을 세는 규칙이라 뜻은 읽지 못합니다
- RSS는 채널마다 최근 15개만 줍니다. 그보다 오래된 영상은 보지 못합니다

## English

Thirteen Claude skills for running a YouTube channel, written in Korean. An outlier finder that ranks videos by views divided by the channel's own median (public RSS, no API key), a title scorer with 16 title formulas, a description linter for chapters and hashtags, checks for Shorts files and thumbnails, a 100-point channel audit, and a Korean humanizer. The skills write and check. You post. MIT.

## 만든 곳

[디비안츠(Deviantce)](https://www.deviantce.com). 고칠 곳이 보이면 이슈로 알려 주세요.
