"""
Discord Bot - 냠냠 디스코드 봇
TTS, 사이퍼즈 랜덤픽, 투표, 주사위 기능을 제공합니다.
"""

import asyncio
import logging
import os
import signal
import sys

import discord
from discord.ext import commands
from dotenv import load_dotenv

# 환경변수 로드
load_dotenv()

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger('discord_bot')

# 봇 인텐트 설정
intents = discord.Intents.default()
intents.message_content = True
intents.voice_states = True

# 봇 인스턴스 생성
bot = commands.Bot(
    command_prefix='!',
    intents=intents,
    description='냠냠 디스코드 봇 - TTS, 사이퍼즈, 투표, 주사위'
)

# 테마 컬러 (Discord Blurple)
EMBED_COLOR = 0x5865F2


@bot.event
async def on_ready():
    """봇이 준비되었을 때 호출"""
    logger.info(f'봇 로그인 완료: {bot.user.name} ({bot.user.id})')
    logger.info(f'연결된 서버 수: {len(bot.guilds)}')
    
    # 상태 메시지 설정
    activity = discord.Activity(
        type=discord.ActivityType.listening,
        name='/help | 냠냠봇'
    )
    await bot.change_presence(activity=activity)
    
    # 슬래시 커맨드 동기화
    try:
        synced = await bot.tree.sync()
        logger.info(f'슬래시 커맨드 동기화 완료: {len(synced)}개')
    except Exception as e:
        logger.error(f'슬래시 커맨드 동기화 실패: {e}')


@bot.event
async def on_command_error(ctx: commands.Context, error: commands.CommandError):
    """명령어 에러 처리"""
    if isinstance(error, commands.CommandNotFound):
        return
    elif isinstance(error, commands.MissingPermissions):
        await ctx.send('❌ 이 명령어를 실행할 권한이 없습니다.')
    elif isinstance(error, commands.BotMissingPermissions):
        await ctx.send('❌ 봇에게 필요한 권한이 없습니다.')
    else:
        logger.error(f'명령어 에러: {error}')
        await ctx.send(f'❌ 오류가 발생했습니다: {error}')


async def load_cogs():
    """Cog 모듈 로드"""
    cog_files = ['tts', 'cyphers', 'poll', 'dice']
    
    for cog in cog_files:
        try:
            await bot.load_extension(f'cogs.{cog}')
            logger.info(f'Cog 로드 완료: {cog}')
        except Exception as e:
            logger.error(f'Cog 로드 실패 ({cog}): {e}')


async def main():
    """메인 함수"""
    token = os.getenv('DISCORD_TOKEN')
    
    if not token:
        logger.error('DISCORD_TOKEN이 설정되지 않았습니다. .env 파일을 확인해주세요.')
        sys.exit(1)
    
    # Graceful shutdown 처리
    async def shutdown():
        logger.info('봇 종료 중...')
        await bot.close()
    
    # 시그널 핸들러 등록 (Unix 시스템)
    if sys.platform != 'win32':
        loop = asyncio.get_event_loop()
        for sig in (signal.SIGTERM, signal.SIGINT):
            loop.add_signal_handler(sig, lambda: asyncio.create_task(shutdown()))
    
    async with bot:
        await load_cogs()
        await bot.start(token)


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info('봇이 종료되었습니다.')
