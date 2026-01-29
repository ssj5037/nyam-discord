"""
주사위 굴리기 Cog
한글/영어 명령어 모두 지원
"""

import logging
import random
import re
from datetime import datetime
from typing import Optional

import discord
from discord import app_commands
from discord.ext import commands

logger = logging.getLogger('discord_bot.dice')

# 테마 컬러
EMBED_COLOR = 0x5865F2


class DiceBase:
    """주사위 공통 로직"""
    
    @staticmethod
    async def roll_dice(interaction: discord.Interaction, input_str: Optional[str]):
        """주사위 굴리기 공통 로직"""
        
        # 기본값
        if input_str is None or input_str.strip() == '':
            count = 1
            sides = 6
        else:
            input_str = input_str.strip().lower()
            
            # XdY 형식 파싱 (예: 2d6, 3d20)
            dice_pattern = re.match(r'^(\d+)d(\d+)$', input_str)
            
            if dice_pattern:
                count = int(dice_pattern.group(1))
                sides = int(dice_pattern.group(2))
            elif input_str.isdigit():
                # 단일 숫자 (최대값으로 해석)
                count = 1
                sides = int(input_str)
            else:
                embed = discord.Embed(
                    title='❌ 입력 오류 / Input Error',
                    description='올바른 형식으로 입력해주세요.\nPlease use correct format.\n\n'
                                '**예시 / Examples:**\n'
                                '`/주사위` or `/dice` - 1d6 (1~6)\n'
                                '`/주사위 20` or `/dice 20` - 1d20 (1~20)\n'
                                '`/주사위 2d6` or `/dice 2d6` - 6면체 2개\n'
                                '`/주사위 3d20` or `/dice 3d20` - 20면체 3개',
                    color=discord.Color.red()
                )
                await interaction.response.send_message(embed=embed, ephemeral=True)
                return
        
        # 제한 검증
        if count < 1 or count > 100:
            embed = discord.Embed(
                title='❌ 입력 오류 / Input Error',
                description='주사위 개수는 1~100 사이로 입력해주세요.\n'
                           'Dice count must be between 1-100.',
                color=discord.Color.red()
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        if sides < 2 or sides > 1000:
            embed = discord.Embed(
                title='❌ 입력 오류 / Input Error',
                description='주사위 면 수는 2~1000 사이로 입력해주세요.\n'
                           'Dice sides must be between 2-1000.',
                color=discord.Color.red()
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        # 주사위 굴리기
        results = [random.randint(1, sides) for _ in range(count)]
        total = sum(results)
        
        # 결과 생성
        if count == 1:
            # 단일 주사위
            embed = discord.Embed(
                title='🎲 주사위 결과 / Dice Result',
                description=f'**{results[0]}**',
                color=EMBED_COLOR,
                timestamp=datetime.now()
            )
            embed.add_field(
                name='주사위 / Dice',
                value=f'1d{sides} (1~{sides})',
                inline=True
            )
        else:
            # 다중 주사위
            embed = discord.Embed(
                title='🎲 주사위 결과 / Dice Result',
                color=EMBED_COLOR,
                timestamp=datetime.now()
            )
            
            # 결과 목록 (최대 20개까지만 표시)
            if len(results) <= 20:
                results_str = ', '.join(map(str, results))
            else:
                results_str = ', '.join(map(str, results[:20])) + f' ... (+{len(results) - 20})'
            
            embed.add_field(
                name=f'주사위 / Dice ({count}d{sides})',
                value=f'`{results_str}`',
                inline=False
            )
            
            embed.add_field(
                name='합계 / Total',
                value=f'**{total}**',
                inline=True
            )
            
            embed.add_field(
                name='평균 / Avg',
                value=f'{total / count:.1f}',
                inline=True
            )
            
            embed.add_field(
                name='최소/최대 / Min/Max',
                value=f'{min(results)} / {max(results)}',
                inline=True
            )
        
        embed.set_footer(
            text=f'요청: {interaction.user.display_name}',
            icon_url=interaction.user.display_avatar.url
        )
        
        await interaction.response.send_message(embed=embed)


class Dice(commands.Cog):
    """주사위 기능 Cog"""
    
    def __init__(self, bot: commands.Bot):
        self.bot = bot
    
    # ============== 한글 명령어 ==============
    @app_commands.command(name='주사위', description='주사위를 굴립니다')
    @app_commands.describe(
        입력='숫자 또는 주사위 표기법 (예: 6, 20, 2d6, 3d20). 기본값: 6'
    )
    async def dice_kr(self, interaction: discord.Interaction, 입력: Optional[str] = None):
        """주사위 명령어 (한글)"""
        await DiceBase.roll_dice(interaction, 입력)
    
    # ============== 영어 명령어 ==============
    @app_commands.command(name='dice', description='Roll dice')
    @app_commands.describe(
        input='Number or dice notation (e.g., 6, 20, 2d6, 3d20). Default: 6'
    )
    async def dice_en(self, interaction: discord.Interaction, input: Optional[str] = None):
        """Roll dice command (English)"""
        await DiceBase.roll_dice(interaction, input)
    
    @app_commands.command(name='roll', description='Roll dice (alias)')
    @app_commands.describe(
        input='Number or dice notation (e.g., 6, 20, 2d6, 3d20). Default: 6'
    )
    async def roll(self, interaction: discord.Interaction, input: Optional[str] = None):
        """Roll dice command (alias)"""
        await DiceBase.roll_dice(interaction, input)


async def setup(bot: commands.Bot):
    """Cog 설정"""
    await bot.add_cog(Dice(bot))
