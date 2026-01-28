# 냠냠 디스코드 봇 🤖

Python으로 만든 Discord 봇입니다. TTS, 사이퍼즈 랜덤픽, 투표, 주사위 기능을 제공합니다.

## ✨ 기능

### 1. 🔊 TTS (Text-to-Speech)
음성 채널에서 메시지를 읽어줍니다.

- `/tts [메시지]` - 메시지를 음성으로 읽어줍니다
- `/tts나가` - 음성 채널에서 퇴장합니다

### 2. 🎮 사이퍼즈 랜덤 픽
사이퍼즈 캐릭터를 랜덤으로 뽑아줍니다.

- `/사이퍼즈 뽑기 [인원]` - 전체 캐릭터 중 랜덤 (1-5명)
- `/사이퍼즈 탱커 [인원]` - 탱커 캐릭터 중 랜덤
- `/사이퍼즈 원딜 [인원]` - 원딜 캐릭터 중 랜덤
- `/사이퍼즈 근딜 [인원]` - 근딜 캐릭터 중 랜덤
- `/사이퍼즈 서폿 [인원]` - 서폿 캐릭터 중 랜덤
- `/사이퍼즈 조합 [탱커] [원딜] [근딜] [서폿]` - 커스텀 조합 생성
- `/cyphers` - 전체 캐릭터 중 1명 랜덤 (영문 별칭)

#### 조합 예시
```
/사이퍼즈 조합 탱커:2 원딜:2 근딜:1 서폿:0  → 탱커2 + 원딜2 + 근딜1
/사이퍼즈 조합 탱커:2 원딜:1 근딜:1 서폿:1  → 정석 5인 조합
```

### 3. 📊 투표
투표를 생성합니다.

- `/투표 [제목] [선택지1] [선택지2] ...` - 투표 생성 (최대 10개 선택지)

### 4. 🎲 주사위
주사위를 굴립니다.

- `/주사위` - 기본 1d6 (1~6)
- `/주사위 [숫자]` - 1부터 해당 숫자까지
- `/주사위 [개수]d[면수]` - 예: 2d20 (20면체 2개)
- `/dice` - 영문 별칭

## 🚀 설치 방법

### 1. 봇 토큰 발급

1. [Discord Developer Portal](https://discord.com/developers/applications)에 접속
2. **New Application** 클릭 → 앱 이름 입력
3. 좌측 메뉴에서 **Bot** 클릭
4. **Reset Token** 클릭 → 토큰 복사 (안전하게 보관!)
5. **Privileged Gateway Intents** 에서 다음 항목 활성화:
   - MESSAGE CONTENT INTENT
   - PRESENCE INTENT
   - SERVER MEMBERS INTENT (선택)

### 2. 봇 서버 초대

1. 좌측 메뉴에서 **OAuth2 > URL Generator** 클릭
2. **SCOPES**에서 `bot`과 `applications.commands` 선택
3. **BOT PERMISSIONS**에서 다음 권한 선택:
   - Send Messages
   - Embed Links
   - Add Reactions
   - Connect (음성 채널)
   - Speak (음성 채널)
   - Use Slash Commands
4. 생성된 URL로 접속하여 서버에 봇 초대

### 3. 환경 설정

```bash
# 저장소 클론 또는 이동
cd nyam-discord

# 가상환경 생성 (권장)
python -m venv venv

# 가상환경 활성화
# macOS/Linux:
source venv/bin/activate
# Windows:
venv\Scripts\activate

# 의존성 설치
pip install -r requirements.txt

# FFmpeg 설치 (TTS 기능에 필요)
# macOS:
brew install ffmpeg
# Ubuntu/Debian:
sudo apt install ffmpeg
# Windows: https://ffmpeg.org/download.html 에서 다운로드

# 환경변수 설정
cp .env.example .env
# .env 파일을 열어 DISCORD_TOKEN 값을 입력
```

### 4. 봇 실행

```bash
python bot.py
```

## 📁 프로젝트 구조

```
nyam-discord/
├── bot.py              # 메인 진입점
├── cogs/
│   ├── __init__.py
│   ├── tts.py          # TTS 기능
│   ├── cyphers.py      # 사이퍼즈 랜덤픽
│   ├── poll.py         # 투표 생성
│   └── dice.py         # 주사위
├── data/
│   └── cyphers.json    # 사이퍼즈 캐릭터 목록
├── requirements.txt
├── .env.example
└── README.md
```

## 🛠 기술 스택

- Python 3.11+
- discord.py 2.3+
- edge-tts (TTS 기능)
- python-dotenv (환경변수 관리)
- PyNaCl (음성 기능)

## 📝 사이퍼즈 캐릭터 데이터

`data/cyphers.json` 파일에 캐릭터 정보가 저장되어 있습니다. 새 캐릭터를 추가하거나 포지션을 수정하려면 해당 파일을 편집하세요.

```json
{
  "characters": [
    {
      "name": "휴톤",
      "positions": ["탱커"]
    },
    {
      "name": "이사벨",
      "positions": ["원딜", "탱커"]
    }
  ]
}
```

### 포지션 종류
- 🛡️ 탱커
- 🏹 원딜
- ⚔️ 근딜
- 💚 서폿

## ⚠️ 주의사항

- TTS 기능을 사용하려면 FFmpeg가 설치되어 있어야 합니다.
- 봇 토큰은 절대 공개하지 마세요! `.env` 파일은 `.gitignore`에 추가하세요.
- 슬래시 커맨드는 봇 재시작 후 동기화까지 시간이 걸릴 수 있습니다.

## 📜 라이선스

MIT License
