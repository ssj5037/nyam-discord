"""
사이퍼즈 능력자 랜덤 픽 Cog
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


class Cyphers(commands.Cog):
    """사이퍼즈 랜덤 픽 Cog"""
    
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.data = CyphersData()
    
    cyphers_group = app_commands.Group(name='사이퍼즈', description='사이퍼즈 능력자 랜덤 픽')
    
    @cyphers_group.command(name='뽑기', description='전체 캐릭터 중 랜덤으로 뽑습니다')
    @app_commands.describe(인원='뽑을 캐릭터 수 (1-5, 기본값: 1)')
    async def random_pick(self, interaction: discord.Interaction, 인원: Optional[int] = 1):
        """전체 캐릭터 랜덤 픽"""
        await self._pick_characters(interaction, None, 인원)
    
    @cyphers_group.command(name='탱커', description='탱커 캐릭터 중 랜덤으로 뽑습니다')
    @app_commands.describe(인원='뽑을 캐릭터 수 (1-5, 기본값: 1)')
    async def pick_tanker(self, interaction: discord.Interaction, 인원: Optional[int] = 1):
        """탱커 랜덤 픽"""
        await self._pick_characters(interaction, '탱커', 인원)
    
    @cyphers_group.command(name='원딜', description='원딜 캐릭터 중 랜덤으로 뽑습니다')
    @app_commands.describe(인원='뽑을 캐릭터 수 (1-5, 기본값: 1)')
    async def pick_ranged(self, interaction: discord.Interaction, 인원: Optional[int] = 1):
        """원딜 랜덤 픽"""
        await self._pick_characters(interaction, '원딜', 인원)
    
    @cyphers_group.command(name='근딜', description='근딜 캐릭터 중 랜덤으로 뽑습니다')
    @app_commands.describe(인원='뽑을 캐릭터 수 (1-5, 기본값: 1)')
    async def pick_melee(self, interaction: discord.Interaction, 인원: Optional[int] = 1):
        """근딜 랜덤 픽"""
        await self._pick_characters(interaction, '근딜', 인원)
    
    @cyphers_group.command(name='서폿', description='서폿 캐릭터 중 랜덤으로 뽑습니다')
    @app_commands.describe(인원='뽑을 캐릭터 수 (1-5, 기본값: 1)')
    async def pick_support(self, interaction: discord.Interaction, 인원: Optional[int] = 1):
        """서폿 랜덤 픽"""
        await self._pick_characters(interaction, '서폿', 인원)
    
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
        """커스텀 조합 생성"""
        total = 탱커 + 원딜 + 근딜 + 서폿
        
        # 인원 검증
        if total > 5:
            embed = discord.Embed(
                title='❌ 조합 오류',
                description=f'총 인원은 5명을 초과할 수 없습니다.\n현재 요청: {total}명',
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
                title='❌ 조합 오류',
                description='최소 1명 이상의 인원을 선택해주세요.',
                color=discord.Color.red()
            )
            await interaction.response.send_message(embed=embed)
            return
        
        for val in [탱커, 원딜, 근딜, 서폿]:
            if val < 0:
                embed = discord.Embed(
                    title='❌ 조합 오류',
                    description='인원 수는 0 이상이어야 합니다.',
                    color=discord.Color.red()
                )
                await interaction.response.send_message(embed=embed)
                return
        
        # 조합 생성
        result = self._generate_team(탱커, 원딜, 근딜, 서폿)
        
        # 결과 생성
        title_parts = []
        if 탱커 > 0:
            title_parts.append(f'탱{탱커}')
        if 원딜 > 0:
            title_parts.append(f'원{원딜}')
        if 근딜 > 0:
            title_parts.append(f'근{근딜}')
        if 서폿 > 0:
            title_parts.append(f'서{서폿}')
        
        embed = discord.Embed(
            title=f'🎮 사이퍼즈 조합 ({"/".join(title_parts)})',
            color=EMBED_COLOR,
            timestamp=datetime.now()
        )
        
        # 경고 메시지 수집
        warnings = []
        
        # 포지션별 결과 추가
        position_order = [('탱커', 탱커), ('원딜', 원딜), ('근딜', 근딜), ('서폿', 서폿)]
        
        for position, count in position_order:
            if count > 0:
                chars = result.get(position, [])
                emoji = POSITION_EMOJI.get(position, '')
                
                if len(chars) < count:
                    warnings.append(f'{position}: {count}명 요청, {len(chars)}명 선택됨 (캐릭터 부족)')
                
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
        
        # 경고 메시지 추가
        if warnings:
            embed.add_field(
                name='⚠️ 주의',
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
    
    async def _pick_characters(
        self,
        interaction: discord.Interaction,
        position: Optional[str],
        count: int
    ):
        """캐릭터 뽑기 공통 로직"""
        # 인원 검증
        if count < 1 or count > 5:
            embed = discord.Embed(
                title='❌ 입력 오류',
                description='인원 수는 1~5 사이로 입력해주세요.',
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
                title='❌ 데이터 오류',
                description='캐릭터 데이터를 불러올 수 없습니다.',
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
                name='⚠️ 주의',
                value=f'{count}명 요청했으나 {picked_count}명만 선택 가능합니다.',
                inline=False
            )
        
        embed.set_footer(
            text=f'요청: {interaction.user.display_name}',
            icon_url=interaction.user.display_avatar.url
        )
        
        await interaction.response.send_message(embed=embed)
    
    def _generate_team(self, tank: int, ranged: int, melee: int, support: int) -> dict:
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
            
            # 해당 포지션의 캐릭터 중 이미 선택되지 않은 캐릭터
            available = [
                c for c in self.data.get_characters_by_position(position)
                if c['name'] not in [s['name'] for s in selected]
            ]
            
            # 랜덤 선택
            pick_count = min(count, len(available))
            picked = random.sample(available, pick_count) if available else []
            
            result[position] = picked
            selected.extend(picked)
        
        return result


# cyphers 별칭 명령어 (영문)
class CyphersAlias(commands.Cog):
    """사이퍼즈 영문 별칭 명령어"""
    
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.data = CyphersData()
    
    @app_commands.command(name='cyphers', description='사이퍼즈 능력자 랜덤 픽 (전체 캐릭터 중 1명)')
    async def cyphers_pick(self, interaction: discord.Interaction):
        """영문 별칭 - 전체 랜덤 1명"""
        cyphers_cog = self.bot.get_cog('Cyphers')
        if cyphers_cog:
            await cyphers_cog._pick_characters(interaction, None, 1)
        else:
            await interaction.response.send_message('❌ 사이퍼즈 기능을 사용할 수 없습니다.')


async def setup(bot: commands.Bot):
    """Cog 설정"""
    await bot.add_cog(Cyphers(bot))
    await bot.add_cog(CyphersAlias(bot))
