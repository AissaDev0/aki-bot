"""
Profile Cog — user profiles, leaderboard, and quick level check.

Commands:
    !perfil [@user]  — Full profile embed
    !top [n]         — Server leaderboard (default 10, max 20)
    !nivel           — Quick inline level summary
"""

import discord
from discord.ext import commands

from config import BOT_PREFIX, BOT_COLOR, BOT_COLOR_ERROR
from utils.database import Database
from utils.embeds import profile_embed, leaderboard_embed, error_embed
from utils.constants import get_title, xp_for_level


class Profile(commands.Cog):
    """Profile, leaderboard, and level commands."""

    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    # ── Helpers ──────────────────────────────────────────────────────────

    @staticmethod
    def _progress_bar(current_xp: int, needed_xp: int, length: int = 10) -> str:
        """Build a text-based progress bar like ▓▓▓▓░░░░░░ 40%."""
        ratio = min(current_xp / needed_xp, 1.0) if needed_xp > 0 else 0
        filled = round(ratio * length)
        bar = "▓" * filled + "░" * (length - filled)
        return f"{bar} {ratio:.0%}"

    async def _ensure_user(
        self, user: discord.Member, guild_id: int
    ) -> dict:
        """Fetch user data; create entry if it doesn't exist yet."""
        data = await self.bot.db.get_user(user.id, guild_id)
        if data is None:
            await self.bot.db.create_user(user.id, guild_id)
            data = await self.bot.db.get_user(user.id, guild_id)
        return data

    # ── !perfil ──────────────────────────────────────────────────────────

    @commands.command(name="perfil", aliases=["profile", "p"])
    @commands.guild_only()
    async def perfil(self, ctx: commands.Context, member: discord.Member = None) -> None:
        """Muestra el perfil completo de un usuario."""
        member = member or ctx.author

        try:
            await self.bot.db.log_command(ctx.author.id, ctx.guild.id, "perfil")

            data = await self._ensure_user(member, ctx.guild.id)

            # Rank in guild
            rank = await self.bot.db.get_user_rank(member.id, ctx.guild.id)

            embed = profile_embed(member, data, rank)
            await ctx.send(embed=embed)

        except Exception as e:
            embed = error_embed(f"No pude cargar el perfil [!]\n`{e}`")
            await ctx.send(embed=embed)

    # ── !top ─────────────────────────────────────────────────────────────

    @commands.command(name="top", aliases=["leaderboard", "lb", "ranking"])
    @commands.guild_only()
    async def top(self, ctx: commands.Context, amount: int = 10) -> None:
        """Muestra el ranking del servidor."""
        amount = max(1, min(amount, 20))  # clamp 1–20

        try:
            await self.bot.db.log_command(ctx.author.id, ctx.guild.id, "top")

            entries = await self.bot.db.get_leaderboard(ctx.guild.id, limit=amount)

            if not entries:
                await ctx.send("No hay datos aún. ¡Hablen más! [!]")
                return

            embed = leaderboard_embed(entries, ctx.guild.name)
            await ctx.send(embed=embed)

        except Exception as e:
            embed = error_embed(f"Error al obtener el ranking [!]\n`{e}`")
            await ctx.send(embed=embed)

    # ── !nivel ───────────────────────────────────────────────────────────

    @commands.command(name="nivel", aliases=["lvl", "level", "xp"])
    @commands.guild_only()
    async def nivel(self, ctx: commands.Context) -> None:
        """Consulta rápida de tu nivel y XP."""
        try:
            await self.bot.db.log_command(ctx.author.id, ctx.guild.id, "nivel")

            data = await self._ensure_user(ctx.author, ctx.guild.id)
            level = data.get("level", 1)
            xp = data.get("xp", 0)
            title = data.get("title") or get_title(level)
            next_xp = xp_for_level(level + 1)

            await ctx.send(
                f"[STATS] **{ctx.author.display_name}** • "
                f"Nivel {level} ({title}) • "
                f"{xp:,}/{next_xp:,} XP"
            )

        except Exception as e:
            embed = error_embed(f"No pude consultar tu nivel [!]\n`{e}`")
            await ctx.send(embed=embed)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Profile(bot))
