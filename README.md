# 냠냠 디스코드 봇 🤖

Python으로 만든 Discord 봇입니다. 사이퍼즈 랜덤픽, 투표, 주사위 기능을 제공합니다.

**한글/영어 명령어 모두 지원!**

## ✨ 기능

### 1. 🎮 사이퍼즈 랜덤 픽

| 한글 명령어 | 영어 명령어 | 설명 |
|------------|------------|------|
| `/사이퍼즈 뽑기 [인원]` | `/cyphers pick [count]` | 전체 캐릭터 중 랜덤 |
| `/사이퍼즈 탱커 [인원]` | `/cyphers tanker [count]` | 탱커 캐릭터 중 랜덤 |
| `/사이퍼즈 원딜 [인원]` | `/cyphers ranged [count]` | 원딜 캐릭터 중 랜덤 |
| `/사이퍼즈 근딜 [인원]` | `/cyphers melee [count]` | 근딜 캐릭터 중 랜덤 |
| `/사이퍼즈 서폿 [인원]` | `/cyphers support [count]` | 서폿 캐릭터 중 랜덤 |
| `/사이퍼즈 조합` | `/cyphers team` | 커스텀 조합 생성 |

#### 조합 예시
```
/사이퍼즈 조합 탱커:2 원딜:2 근딜:1 서폿:0
/cyphers team tanker:2 ranged:1 melee:1 support:1
```

### 2. 📊 투표

| 한글 명령어 | 영어 명령어 | 설명 |
|------------|------------|------|
| `/투표 [제목] [선택지...]` | `/poll [title] [options...]` | 투표 생성 (최대 10개) |

### 3. 🎲 주사위

| 한글 명령어 | 영어 명령어 | 설명 |
|------------|------------|------|
| `/주사위` | `/dice` 또는 `/roll` | 1d6 (1~6) |
| `/주사위 20` | `/dice 20` | 1d20 (1~20) |
| `/주사위 2d6` | `/dice 2d6` | 6면체 2개 |

## 🚀 설치 방법

### 1. 봇 토큰 발급

1. [Discord Developer Portal](https://discord.com/developers/applications)에 접속
2. **New Application** 클릭 → 앱 이름 입력
3. 좌측 메뉴에서 **Bot** 클릭
4. **Reset Token** 클릭 → 토큰 복사 (안전하게 보관!)
5. **MESSAGE CONTENT INTENT** 활성화

### 2. 봇 서버 초대

1. 좌측 메뉴에서 **OAuth2 > URL Generator** 클릭
2. **SCOPES**에서 `bot`과 `applications.commands` 선택
3. **BOT PERMISSIONS**에서 권한 선택:
   - Send Messages
   - Embed Links
   - Add Reactions
   - Use Slash Commands
4. 생성된 URL로 접속하여 서버에 봇 초대

### 3. 로컬 실행

```bash
cd nyam-discord

# 가상환경 생성 (권장)
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 의존성 설치
pip install -r requirements.txt

# 환경변수 설정
cp .env.example .env
# .env 파일에 DISCORD_TOKEN 입력

# 봇 실행
python bot.py
```

### 4. Fly.io 배포 (24시간 운영)

```bash
# Fly CLI 설치
brew install flyctl

# 로그인
flyctl auth login

# 앱 생성 및 배포
flyctl launch
flyctl secrets set DISCORD_TOKEN=your_token
flyctl deploy
```

## 📁 프로젝트 구조

```
nyam-discord/
├── bot.py              # 메인 진입점
├── cogs/
│   ├── __init__.py
│   ├── cyphers.py      # 사이퍼즈 랜덤픽 (한글/영어)
│   ├── poll.py         # 투표 생성 (한글/영어)
│   └── dice.py         # 주사위 (한글/영어)
├── data/
│   └── cyphers.json    # 사이퍼즈 캐릭터 목록
├── Dockerfile
├── fly.toml
├── requirements.txt
├── .env.example
└── README.md
```

## 🛠 기술 스택

- Python 3.11+
- discord.py 2.3+
- python-dotenv

## 📝 사이퍼즈 캐릭터 데이터

`data/cyphers.json` 파일에 캐릭터 정보가 저장되어 있습니다.

### 포지션 종류
- 🛡️ 탱커 (Tanker)
- 🏹 원딜 (Ranged)
- ⚔️ 근딜 (Melee)
- 💚 서폿 (Support)

## 📜 라이선스

MIT License
