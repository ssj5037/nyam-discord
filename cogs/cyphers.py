"""
사이퍼즈 능력자 랜덤 픽 Cog
한글/영어 명령어 모두 지원
"""

import json
import logging
import os
import random
from datetime import datetime
from typing import Optional

import discord
from discord import app_commands
from discord.ext import commands

logger = logging.getLogger('discord_bot.cyphers')

# 테마 컬러
EMBED_COLOR = 0x5865F2

# 포지션 이모지
POSITION_EMOJI = {
    '탱커': '🛡️',
    '원딜': '🏹',
    '근딜': '⚔️',
    '서폿': '💚'
}

# 영어-한글 포지션 매핑
POSITION_MAP = {
    'tanker': '탱커',
    'tank': '탱커',
    'ranged': '원딜',
    'melee': '근딜',
    'support': '서폿'
}


class CyphersData:
    """사이퍼즈 캐릭터 데이터 관리 클래스"""
    
    def __init__(self):
        self.characters = []
        self.load_data()
    
    def load_data(self):
        """JSON 파일에서 데이터 로드"""
        data_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'cyphers.json')
        
        try:
            with open(data_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.characters = data.get('characters', [])
            logger.info(f'사이퍼즈 데이터 로드 완료: {len(self.characters)}명')
        except FileNotFoundError:
            logger.error('cyphers.json 파일을 찾을 수 없습니다.')
            self.characters = []
        except json.JSONDecodeError as e:
            logger.error(f'cyphers.json 파싱 오류: {e}')
            self.characters = []
    
    def get_all_characters(self) -> list[dict]:
        """전체 캐릭터 목록 반환"""
        return self.characters
    
    def get_characters_by_position(self, position: str) -> list[dict]:
        """특정 포지션의 캐릭터 목록 반환"""
        return [c for c in self.characters if position in c.get('positions', [])]
    
    def format_positions(self, positions: list[str]) -> str:
        """포지션 목록을 이모지 문자열로 변환"""
        emojis = [POSITION_EMOJI.get(p, p) for p in positions]
        names = '/'.join(positions)
        return f"{''.join(emojis)} {names}"


class CyphersBase:
    """사이퍼즈 공통 로직"""
    
    def __init__(self, data: CyphersData):
        self.data = data
    
    async def pick_characters(
        self,
        interaction: discord.Interaction,
        position: Optional[str],
        count: int
    ):
        """캐릭터 뽑기 공통 로직"""
        # 인원 검증
        if count < 1 or count > 5:
            embed = discord.Embed(
                title='❌ 입력 오류 / Input Error',
                description='인원 수는 1~5 사이로 입력해주세요.\nPlease enter a number between 1-5.',
                color=discord.Color.red()
            )
            await interaction.response.send_message(embed=embed)
            return
        
        # 캐릭터 목록 가져오기
        if position:
            characters = self.data.get_characters_by_position(position)
            title = f'{POSITION_EMOJI.get(position, "")} {position} 랜덤 픽'
        else:
            characters = self.data.get_all_characters()
            title = '🎮 사이퍼즈 랜덤 픽'
        
        if not characters:
            embed = discord.Embed(
                title='❌ 데이터 오류 / Data Error',
                description='캐릭터 데이터를 불러올 수 없습니다.\nCannot load character data.',
                color=discord.Color.red()
            )
            await interaction.response.send_message(embed=embed)
            return
        
        # 랜덤 선택
        picked_count = min(count, len(characters))
        picked = random.sample(characters, picked_count)
        
        # 결과 생성
        embed = discord.Embed(
            title=title,
            color=EMBED_COLOR,
            timestamp=datetime.now()
        )
        
        char_lines = []
        for char in picked:
            positions = char.get('positions', [])
            pos_display = self.data.format_positions(positions)
            char_lines.append(f"**{char['name']}** - {pos_display}")
        
        embed.description = '\n'.join(char_lines)
        
        if picked_count < count:
            embed.add_field(
                name='⚠️ 주의 / Warning',
                value=f'{count}명 요청, {picked_count}명만 선택 가능\n'
                      f'Requested {count}, only {picked_count} available',
                inline=False
            )
        
        embed.set_footer(
            text=f'요청: {interaction.user.display_name}',
            icon_url=interaction.user.display_avatar.url
        )
        
        await interaction.response.send_message(embed=embed)
    
    def generate_team(self, tank: int, ranged: int, melee: int, support: int) -> dict:
        """커스텀 조합 생성"""
        selected = []
        result = {'탱커': [], '원딜': [], '근딜': [], '서폿': []}
        
        position_counts = [
            ('탱커', tank),
            ('원딜', ranged),
            ('근딜', melee),
            ('서폿', support)
        ]
        
        for position, count in position_counts:
            if count <= 0:
                continue
            
            available = [
                c for c in self.data.get_characters_by_position(position)
                if c['name'] not in [s['name'] for s in selected]
            ]
            
            pick_count = min(count, len(available))
            picked = random.sample(available, pick_count) if available else []
            
            result[position] = picked
            selected.extend(picked)
        
        return result
    
    async def team_composition(
        self,
        interaction: discord.Interaction,
        tank: int,
        ranged: int,
        melee: int,
        support: int
    ):
        """커스텀 조합 생성 공통 로직"""
        total = tank + ranged + melee + support
        
        # 인원 검증
        if total > 5:
            embed = discord.Embed(
                title='❌ 조합 오류 / Team Error',
                description=f'총 인원은 5명을 초과할 수 없습니다.\n'
                           f'Total cannot exceed 5.\n현재/Current: {total}명',
                color=discord.Color.red()
            )
            embed.set_footer(
                text=f'요청: {interaction.user.display_name}',
                icon_url=interaction.user.display_avatar.url
            )
            await interaction.response.send_message(embed=embed)
            return
        
        if total == 0:
            embed = discord.Embed(
                title='❌ 조합 오류 / Team Error',
                description='최소 1명 이상 선택해주세요.\nPlease select at least 1.',
                color=discord.Color.red()
            )
            await interaction.response.send_message(embed=embed)
            return
        
        for val in [tank, ranged, melee, support]:
            if val < 0:
                embed = discord.Embed(
                    title='❌ 조합 오류 / Team Error',
                    description='인원 수는 0 이상이어야 합니다.\nCount must be 0 or greater.',
                    color=discord.Color.red()
                )
                await interaction.response.send_message(embed=embed)
                return
        
        # 조합 생성
        result = self.generate_team(tank, ranged, melee, support)
        
        # 결과 생성
        title_parts = []
        if tank > 0:
            title_parts.append(f'탱{tank}')
        if ranged > 0:
            title_parts.append(f'원{ranged}')
        if melee > 0:
            title_parts.append(f'근{melee}')
        if support > 0:
            title_parts.append(f'서{support}')
        
        embed = discord.Embed(
            title=f'🎮 사이퍼즈 조합 ({"/".join(title_parts)})',
            color=EMBED_COLOR,
            timestamp=datetime.now()
        )
        
        warnings = []
        position_order = [('탱커', tank), ('원딜', ranged), ('근딜', melee), ('서폿', support)]
        
        for position, count in position_order:
            if count > 0:
                chars = result.get(position, [])
                emoji = POSITION_EMOJI.get(position, '')
                
                if len(chars) < count:
                    warnings.append(f'{position}: {count}명 요청, {len(chars)}명 선택됨')
                
                if chars:
                    char_lines = []
                    for char in chars:
                        positions = char.get('positions', [position])
                        if len(positions) > 1:
                            pos_display = self.data.format_positions(positions)
                            char_lines.append(f"• {char['name']} ({pos_display})")
                        else:
                            char_lines.append(f"• {char['name']}")
                    
                    embed.add_field(
                        name=f'{emoji} {position}',
                        value='\n'.join(char_lines),
                        inline=False
                    )
        
        if warnings:
            embed.add_field(
                name='⚠️ 주의 / Warning',
                value='\n'.join(warnings),
                inline=False
            )
        
        embed.add_field(
            name='━━━━━━━━━━━━━━━━━',
            value='\u200b',
            inline=False
        )
        
        embed.set_footer(
            text=f'요청: {interaction.user.display_name}',
            icon_url=interaction.user.display_avatar.url
        )
        
        await interaction.response.send_message(embed=embed)


# ============== 한글 명령어 ==============
class Cyphers(commands.Cog):
    """사이퍼즈 랜덤 픽 (한글)"""
    
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.data = CyphersData()
        self.base = CyphersBase(self.data)
    
    cyphers_group = app_commands.Group(name='사이퍼즈', description='사이퍼즈 능력자 랜덤 픽')
    
    @cyphers_group.command(name='뽑기', description='전체 캐릭터 중 랜덤으로 뽑습니다')
    @app_commands.describe(인원='뽑을 캐릭터 수 (1-5, 기본값: 1)')
    async def random_pick(self, interaction: discord.Interaction, 인원: Optional[int] = 1):
        await self.base.pick_characters(interaction, None, 인원)
    
    @cyphers_group.command(name='탱커', description='탱커 캐릭터 중 랜덤으로 뽑습니다')
    @app_commands.describe(인원='뽑을 캐릭터 수 (1-5, 기본값: 1)')
    async def pick_tanker(self, interaction: discord.Interaction, 인원: Optional[int] = 1):
        await self.base.pick_characters(interaction, '탱커', 인원)
    
    @cyphers_group.command(name='원딜', description='원딜 캐릭터 중 랜덤으로 뽑습니다')
    @app_commands.describe(인원='뽑을 캐릭터 수 (1-5, 기본값: 1)')
    async def pick_ranged(self, interaction: discord.Interaction, 인원: Optional[int] = 1):
        await self.base.pick_characters(interaction, '원딜', 인원)
    
    @cyphers_group.command(name='근딜', description='근딜 캐릭터 중 랜덤으로 뽑습니다')
    @app_commands.describe(인원='뽑을 캐릭터 수 (1-5, 기본값: 1)')
    async def pick_melee(self, interaction: discord.Interaction, 인원: Optional[int] = 1):
        await self.base.pick_characters(interaction, '근딜', 인원)
    
    @cyphers_group.command(name='서폿', description='서폿 캐릭터 중 랜덤으로 뽑습니다')
    @app_commands.describe(인원='뽑을 캐릭터 수 (1-5, 기본값: 1)')
    async def pick_support(self, interaction: discord.Interaction, 인원: Optional[int] = 1):
        await self.base.pick_characters(interaction, '서폿', 인원)
    
    @cyphers_group.command(name='조합', description='커스텀 조합을 생성합니다')
    @app_commands.describe(
        탱커='탱커 인원수 (0-5)',
        원딜='원딜 인원수 (0-5)',
        근딜='근딜 인원수 (0-5)',
        서폿='서폿 인원수 (0-5)'
    )
    async def team_composition(
        self,
        interaction: discord.Interaction,
        탱커: int = 2,
        원딜: int = 1,
        근딜: int = 1,
        서폿: int = 1
    ):
        await self.base.team_composition(interaction, 탱커, 원딜, 근딜, 서폿)


# ============== 영어 명령어 ==============
class CyphersEN(commands.Cog):
    """Cyphers Random Pick (English)"""
    
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.data = CyphersData()
        self.base = CyphersBase(self.data)
    
    cyphers_en_group = app_commands.Group(name='cyphers', description='Cyphers character random pick')
    
    @cyphers_en_group.command(name='pick', description='Random pick from all characters')
    @app_commands.describe(count='Number of characters to pick (1-5, default: 1)')
    async def random_pick(self, interaction: discord.Interaction, count: Optional[int] = 1):
        await self.base.pick_characters(interaction, None, count)
    
    @cyphers_en_group.command(name='tanker', description='Random pick from tanker characters')
    @app_commands.describe(count='Number of characters to pick (1-5, default: 1)')
    async def pick_tanker(self, interaction: discord.Interaction, count: Optional[int] = 1):
        await self.base.pick_characters(interaction, '탱커', count)
    
    @cyphers_en_group.command(name='ranged', description='Random pick from ranged dealer characters')
    @app_commands.describe(count='Number of characters to pick (1-5, default: 1)')
    async def pick_ranged(self, interaction: discord.Interaction, count: Optional[int] = 1):
        await self.base.pick_characters(interaction, '원딜', count)
    
    @cyphers_en_group.command(name='melee', description='Random pick from melee dealer characters')
    @app_commands.describe(count='Number of characters to pick (1-5, default: 1)')
    async def pick_melee(self, interaction: discord.Interaction, count: Optional[int] = 1):
        await self.base.pick_characters(interaction, '근딜', count)
    
    @cyphers_en_group.command(name='support', description='Random pick from support characters')
    @app_commands.describe(count='Number of characters to pick (1-5, default: 1)')
    async def pick_support(self, interaction: discord.Interaction, count: Optional[int] = 1):
        await self.base.pick_characters(interaction, '서폿', count)
    
    @cyphers_en_group.command(name='team', description='Generate custom team composition')
    @app_commands.describe(
        tanker='Number of tankers (0-5)',
        ranged='Number of ranged dealers (0-5)',
        melee='Number of melee dealers (0-5)',
        support='Number of supports (0-5)'
    )
    async def team_composition(
        self,
        interaction: discord.Interaction,
        tanker: int = 2,
        ranged: int = 1,
        melee: int = 1,
        support: int = 1
    ):
        await self.base.team_composition(interaction, tanker, ranged, melee, support)


async def setup(bot: commands.Bot):
    """Cog 설정"""
    await bot.add_cog(Cyphers(bot))
    await bot.add_cog(CyphersEN(bot))
