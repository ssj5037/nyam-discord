"""
투표 생성 Cog
한글/영어 명령어 모두 지원
"""

import logging
from datetime import datetime
from typing import Optional

import discord
from discord import app_commands
from discord.ext import commands

logger = logging.getLogger('discord_bot.poll')

# 테마 컬러
EMBED_COLOR = 0x5865F2

# 숫자 이모지
NUMBER_EMOJIS = ['1️⃣', '2️⃣', '3️⃣', '4️⃣', '5️⃣', '6️⃣', '7️⃣', '8️⃣', '9️⃣', '🔟']


class PollBase:
    """투표 공통 로직"""
    
    @staticmethod
    async def create_poll(
        interaction: discord.Interaction,
        title: str,
        choices: list[str]
    ):
        """투표 생성 공통 로직"""
        # 선택지 개수 검증
        if len(choices) < 2:
            embed = discord.Embed(
                title='❌ 투표 오류 / Poll Error',
                description='최소 2개의 선택지가 필요합니다.\nAt least 2 options required.',
                color=discord.Color.red()
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        if len(choices) > 10:
            embed = discord.Embed(
                title='❌ 투표 오류 / Poll Error',
                description='최대 10개의 선택지만 가능합니다.\nMaximum 10 options allowed.',
                color=discord.Color.red()
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        # 제목 길이 검증
        if len(title) > 256:
            embed = discord.Embed(
                title='❌ 투표 오류 / Poll Error',
                description='제목은 256자 이내로 입력해주세요.\nTitle must be under 256 characters.',
                color=discord.Color.red()
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        # 투표 Embed 생성
        embed = discord.Embed(
            title=f'📊 {title}',
            color=EMBED_COLOR,
            timestamp=datetime.now()
        )
        
        # 선택지 추가
        description_lines = []
        for i, choice in enumerate(choices):
            description_lines.append(f'{NUMBER_EMOJIS[i]} {choice}')
        
        embed.description = '\n\n'.join(description_lines)
        
        embed.set_footer(
            text=f'생성자: {interaction.user.display_name}',
            icon_url=interaction.user.display_avatar.url
        )
        
        # 메시지 전송
        await interaction.response.send_message(embed=embed)
        
        # 원본 메시지 가져오기
        message = await interaction.original_response()
        
        # 리액션 추가
        for i in range(len(choices)):
            try:
                await message.add_reaction(NUMBER_EMOJIS[i])
            except discord.HTTPException as e:
                logger.error(f'리액션 추가 실패: {e}')


class Poll(commands.Cog):
    """투표 기능 Cog"""
    
    def __init__(self, bot: commands.Bot):
        self.bot = bot
    
    # ============== 한글 명령어 ==============
    @app_commands.command(name='투표', description='투표를 생성합니다')
    @app_commands.describe(
        제목='투표 제목',
        선택지1='첫 번째 선택지',
        선택지2='두 번째 선택지',
        선택지3='세 번째 선택지 (선택)',
        선택지4='네 번째 선택지 (선택)',
        선택지5='다섯 번째 선택지 (선택)',
        선택지6='여섯 번째 선택지 (선택)',
        선택지7='일곱 번째 선택지 (선택)',
        선택지8='여덟 번째 선택지 (선택)',
        선택지9='아홉 번째 선택지 (선택)',
        선택지10='열 번째 선택지 (선택)'
    )
    async def poll_kr(
        self,
        interaction: discord.Interaction,
        제목: str,
        선택지1: str,
        선택지2: str,
        선택지3: Optional[str] = None,
        선택지4: Optional[str] = None,
        선택지5: Optional[str] = None,
        선택지6: Optional[str] = None,
        선택지7: Optional[str] = None,
        선택지8: Optional[str] = None,
        선택지9: Optional[str] = None,
        선택지10: Optional[str] = None
    ):
        """투표 생성 명령어 (한글)"""
        choices = [선택지1, 선택지2]
        optional = [선택지3, 선택지4, 선택지5, 선택지6, 선택지7, 선택지8, 선택지9, 선택지10]
        choices.extend([c for c in optional if c])
        await PollBase.create_poll(interaction, 제목, choices)
    
    # ============== 영어 명령어 ==============
    @app_commands.command(name='poll', description='Create a poll')
    @app_commands.describe(
        title='Poll title',
        option1='First option',
        option2='Second option',
        option3='Third option (optional)',
        option4='Fourth option (optional)',
        option5='Fifth option (optional)',
        option6='Sixth option (optional)',
        option7='Seventh option (optional)',
        option8='Eighth option (optional)',
        option9='Ninth option (optional)',
        option10='Tenth option (optional)'
    )
    async def poll_en(
        self,
        interaction: discord.Interaction,
        title: str,
        option1: str,
        option2: str,
        option3: Optional[str] = None,
        option4: Optional[str] = None,
        option5: Optional[str] = None,
        option6: Optional[str] = None,
        option7: Optional[str] = None,
        option8: Optional[str] = None,
        option9: Optional[str] = None,
        option10: Optional[str] = None
    ):
        """Create poll command (English)"""
        choices = [option1, option2]
        optional = [option3, option4, option5, option6, option7, option8, option9, option10]
        choices.extend([c for c in optional if c])
        await PollBase.create_poll(interaction, title, choices)


async def setup(bot: commands.Bot):
    """Cog 설정"""
    await bot.add_cog(Poll(bot))
