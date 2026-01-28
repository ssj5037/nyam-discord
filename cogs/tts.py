"""
TTS (Text-to-Speech) Cog
사용자가 음성 채널에 있을 때 메시지를 읽어주는 기능
"""

import asyncio
import io
import logging
import os
import tempfile

import discord
from discord import app_commands
from discord.ext import commands

try:
    import edge_tts
    EDGE_TTS_AVAILABLE = True
except ImportError:
    EDGE_TTS_AVAILABLE = False

logger = logging.getLogger('discord_bot.tts')

# 테마 컬러
EMBED_COLOR = 0x5865F2


class TTS(commands.Cog):
    """TTS 기능을 제공하는 Cog"""
    
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.voice_clients: dict[int, discord.VoiceClient] = {}
        self.tts_queue: dict[int, asyncio.Queue] = {}
        self.is_playing: dict[int, bool] = {}
    
    @app_commands.command(name='tts', description='음성 채널에서 메시지를 읽어줍니다')
    @app_commands.describe(메시지='읽어줄 메시지를 입력하세요')
    async def tts(self, interaction: discord.Interaction, 메시지: str):
        """TTS 명령어"""
        
        # edge-tts 사용 가능 여부 확인
        if not EDGE_TTS_AVAILABLE:
            embed = discord.Embed(
                title='❌ TTS 오류',
                description='edge-tts 라이브러리가 설치되지 않았습니다.\n`pip install edge-tts`로 설치해주세요.',
                color=discord.Color.red()
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        # 사용자가 음성 채널에 있는지 확인
        if not interaction.user.voice or not interaction.user.voice.channel:
            embed = discord.Embed(
                title='❌ 음성 채널 필요',
                description='TTS를 사용하려면 먼저 음성 채널에 접속해주세요.',
                color=discord.Color.red()
            )
            embed.set_footer(text=f'요청: {interaction.user.display_name}')
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        voice_channel = interaction.user.voice.channel
        guild_id = interaction.guild_id
        
        # 메시지 길이 제한
        if len(메시지) > 500:
            embed = discord.Embed(
                title='❌ 메시지 길이 초과',
                description='메시지는 500자 이내로 입력해주세요.',
                color=discord.Color.red()
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        await interaction.response.defer()
        
        try:
            # TTS 음성 생성
            communicate = edge_tts.Communicate(메시지, voice='ko-KR-SunHiNeural')
            
            # 임시 파일로 저장
            with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as tmp_file:
                tmp_path = tmp_file.name
                await communicate.save(tmp_path)
            
            # 음성 채널 연결
            voice_client = interaction.guild.voice_client
            
            if voice_client is None:
                voice_client = await voice_channel.connect()
            elif voice_client.channel != voice_channel:
                await voice_client.move_to(voice_channel)
            
            # 이미 재생 중이면 대기
            if voice_client.is_playing():
                voice_client.stop()
            
            # 음성 재생
            audio_source = discord.FFmpegPCMAudio(tmp_path)
            
            def after_playing(error):
                if error:
                    logger.error(f'TTS 재생 오류: {error}')
                
                # 임시 파일 삭제
                try:
                    os.unlink(tmp_path)
                except Exception:
                    pass
                
                # 음성 채널 퇴장 (비동기로 처리)
                asyncio.run_coroutine_threadsafe(
                    self._leave_after_delay(voice_client, guild_id),
                    self.bot.loop
                )
            
            voice_client.play(audio_source, after=after_playing)
            
            # 응답 메시지
            embed = discord.Embed(
                title='🔊 TTS 재생 중',
                description=f'```{메시지}```',
                color=EMBED_COLOR
            )
            embed.set_footer(
                text=f'요청: {interaction.user.display_name}',
                icon_url=interaction.user.display_avatar.url
            )
            
            await interaction.followup.send(embed=embed)
            
        except Exception as e:
            logger.error(f'TTS 오류: {e}')
            embed = discord.Embed(
                title='❌ TTS 오류',
                description=f'음성 생성 중 오류가 발생했습니다.\n```{str(e)}```',
                color=discord.Color.red()
            )
            await interaction.followup.send(embed=embed)
    
    async def _leave_after_delay(self, voice_client: discord.VoiceClient, guild_id: int):
        """재생 완료 후 일정 시간 뒤에 음성 채널 퇴장"""
        await asyncio.sleep(1)  # 1초 대기
        
        # 다른 TTS가 재생 중이 아니면 퇴장
        if voice_client and voice_client.is_connected() and not voice_client.is_playing():
            await voice_client.disconnect()
    
    @app_commands.command(name='tts나가', description='봇을 음성 채널에서 퇴장시킵니다')
    async def tts_leave(self, interaction: discord.Interaction):
        """TTS 봇 퇴장 명령어"""
        voice_client = interaction.guild.voice_client
        
        if voice_client and voice_client.is_connected():
            await voice_client.disconnect()
            embed = discord.Embed(
                title='👋 음성 채널 퇴장',
                description='음성 채널에서 나갔습니다.',
                color=EMBED_COLOR
            )
        else:
            embed = discord.Embed(
                title='❌ 오류',
                description='현재 음성 채널에 연결되어 있지 않습니다.',
                color=discord.Color.red()
            )
        
        embed.set_footer(
            text=f'요청: {interaction.user.display_name}',
            icon_url=interaction.user.display_avatar.url
        )
        await interaction.response.send_message(embed=embed)


async def setup(bot: commands.Bot):
    """Cog 설정"""
    await bot.add_cog(TTS(bot))
