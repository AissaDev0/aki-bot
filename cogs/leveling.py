"""
Leveling Cog — XP & level progression.

Awards XP on messages (with cooldown), detects level-ups, and announces
them with Ruki's signature charm.
"""

import random

import discord
from discord.ext import commands

from config import BOT_PREFIX, XP_COOLDOWN, XP_PER_MESSAGE
from utils.database import Database
from utils.embeds import levelup_embed
from utils.constants import get_title, xp_for_level, RUKI_LEVELUP_MESSAGES


class Leveling(commands.Cog):
    """Passive XP system — gain XP by chatting."""

    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message) -> None:
        # ── Guards ───────────────────────────────────────────────────
        # Ignore bots
        if message.author.bot:
            return

        # Ignore DMs
        if message.guild is None:
            return

        # Ignore command messages
        if message.content.startswith(BOT_PREFIX):
            return

        user_id = message.author.id
        guild_id = message.guild.id

        # ── Cooldown check ───────────────────────────────────────────
        allowed, _ = self.bot.cooldowns.check(f"xp:{guild_id}:{user_id}", XP_COOLDOWN)
        if not allowed:
            return

        # ── Award XP ─────────────────────────────────────────────────
        xp_min, xp_max = XP_PER_MESSAGE
        xp_gained = random.randint(xp_min, xp_max)

        try:
            new_xp, new_level, leveled_up = await self.bot.db.update_xp(
                user_id=user_id,
                guild_id=guild_id,
                xp_amount=xp_gained,
            )
        except Exception:
            # Silently fail — XP isn't critical enough to crash
            return

        # ── Level-up announcement ────────────────────────────────────
        if leveled_up:
            title = get_title(new_level)
            congrats = random.choice(RUKI_LEVELUP_MESSAGES)

            try:
                embed = levelup_embed(
                    user=message.author,
                    new_level=new_level,
                    new_title=title,
                )
                await message.channel.send(
                    content=f"{message.author.mention} {congrats}",
                    embed=embed,
                )
            except discord.Forbidden:
                # No permission to send in this channel — skip
                pass

            # Update stored title
            try:
                await self.bot.db.update_title(
                    user_id=user_id,
                    guild_id=guild_id,
                    title=title,
                )
            except Exception:
                pass


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Leveling(bot))
