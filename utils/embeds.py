"""
Helpers de embeds para Ruki.
Genera embeds bonitos y consistentes en toda la aplicación.
"""

from datetime import datetime, timezone

import discord

from config import (
    BOT_COLOR,
    BOT_COLOR_ERROR,
    BOT_COLOR_LOVE,
    BOT_COLOR_SUCCESS,
    BOT_COLOR_WARNING,
)
from utils.constants import MOODS, get_title, xp_for_level

FOOTER_TEXT = "[BOT] Ruki • Espíritu Digital"


def _progress_bar(current: int, total: int, length: int = 10) -> str:
    """Genera una barra de progreso."""
    if total <= 0:
        return "▱" * length + " 0%"
    filled = int(length * current / total)
    filled = min(filled, length)
    bar = "▰" * filled + "▱" * (length - filled)
    percent = int(current / total * 100)
    return f"{bar} {percent}%"


def ruki_embed(
    title: str,
    description: str,
    color: int | None = None,
    mood: str | None = None,
) -> discord.Embed:
    """Embed estándar con estilo Ruki."""
    if color is None:
        if mood and mood in MOODS:
            color = MOODS[mood]["color"]
        else:
            color = BOT_COLOR

    embed = discord.Embed(
        title=title,
        description=description,
        color=color,
        timestamp=datetime.now(timezone.utc),
    )
    footer = FOOTER_TEXT
    if mood and mood in MOODS:
        footer += f" • {MOODS[mood]['emoji']} {mood.capitalize()}"
    embed.set_footer(text=footer)
    return embed


def profile_embed(
    user: discord.Member, data: dict, rank: int
) -> discord.Embed:
    """Tarjeta de perfil con nivel, XP, título y barra de progreso."""
    level = data.get("level", 1)
    xp = data.get("xp", 0)
    title = data.get("title", get_title(level))
    total_messages = data.get("total_messages", 0)
    streak = data.get("streak_days", 0)

    xp_current_level = xp_for_level(level)
    xp_next_level = xp_for_level(level + 1)
    xp_in_level = xp - xp_current_level
    xp_needed = xp_next_level - xp_current_level
    bar = _progress_bar(max(xp_in_level, 0), max(xp_needed, 1))

    embed = discord.Embed(
        title=f"[PROFILE] Perfil de {user.display_name}",
        color=BOT_COLOR,
        timestamp=datetime.now(timezone.utc),
    )

    embed.set_thumbnail(url=user.display_avatar.url)

    embed.add_field(
        name="[TITLE] Título",
        value=title,
        inline=True,
    )
    embed.add_field(
        name="[LEVEL] Nivel",
        value=f"**{level}**",
        inline=True,
    )
    embed.add_field(
        name="[RANK] Rank",
        value=f"#{rank}",
        inline=True,
    )
    embed.add_field(
        name="[XP] XP",
        value=f"`{xp:,}` / `{xp_next_level:,}`",
        inline=True,
    )
    embed.add_field(
        name="[MESSAGES] Mensajes",
        value=f"`{total_messages:,}`",
        inline=True,
    )
    embed.add_field(
        name="[STREAK] Racha",
        value=f"`{streak}` días",
        inline=True,
    )
    embed.add_field(
        name="[PROGRESS] Progreso",
        value=f"```{bar}```",
        inline=False,
    )

    embed.set_footer(text=FOOTER_TEXT)
    return embed


def levelup_embed(
    user: discord.Member, new_level: int, new_title: str
) -> discord.Embed:
    """Embed de celebración por subir de nivel."""
    embed = discord.Embed(
        title="[LEVEL UP] ¡LEVEL UP!",
        description=(
            f"**{user.display_name}** subió al nivel **{new_level}**!\n\n"
            f"[TITLE] Nuevo título: **{new_title}**"
        ),
        color=BOT_COLOR_SUCCESS,
        timestamp=datetime.now(timezone.utc),
    )
    embed.set_thumbnail(url=user.display_avatar.url)
    embed.set_footer(text=FOOTER_TEXT)
    return embed


def leaderboard_embed(
    entries: list[dict], guild_name: str
) -> discord.Embed:
    """Tabla de clasificación formateada."""
    medals = {1: "[1st]", 2: "[2nd]", 3: "[3rd]"}
    lines = []

    for i, entry in enumerate(entries, start=1):
        medal = medals.get(i, f"`{i}.`")
        user_id = entry["user_id"]
        level = entry.get("level", 1)
        xp = entry.get("xp", 0)
        title = entry.get("title", get_title(level))
        lines.append(
            f"{medal} <@{user_id}> — Nv.**{level}** • `{xp:,}` XP\n"
            f"╰ {title}"
        )

    description = "\n\n".join(lines) if lines else "*No hay datos todavía. ¡Hablen más!*"

    embed = discord.Embed(
        title=f"[LEADERBOARD] Leaderboard — {guild_name}",
        description=description,
        color=BOT_COLOR,
        timestamp=datetime.now(timezone.utc),
    )
    embed.set_footer(text=FOOTER_TEXT)
    return embed


def error_embed(message: str) -> discord.Embed:
    """Embed de error con estilo Ruki."""
    embed = discord.Embed(
        title="[ERROR] Oops...",
        description=message,
        color=BOT_COLOR_ERROR,
        timestamp=datetime.now(timezone.utc),
    )
    embed.set_footer(text=FOOTER_TEXT)
    return embed


def ship_embed(
    user1: discord.Member,
    user2: discord.Member,
    percentage: int,
    bar: str,
) -> discord.Embed:
    """Embed de compatibilidad amorosa."""
    if percentage >= 80:
        color = BOT_COLOR_LOVE
        verdict = "[LOVE] ¡Están hechos el uno para el otro!"
    elif percentage >= 60:
        color = 0xFF9FF3
        verdict = "[LOVE] Hay química, eh~"
    elif percentage >= 40:
        color = BOT_COLOR_WARNING
        verdict = "[WARNING] Podría funcionar... con esfuerzo."
    elif percentage >= 20:
        color = 0x95A5A6
        verdict = "[SAD] Mmm, mejor como amigos."
    else:
        color = BOT_COLOR_ERROR
        verdict = "[ERROR] No. Solo... no. [!]"

    embed = discord.Embed(
        title=f"[SHIP] Ship: {user1.display_name} x {user2.display_name}",
        description=(
            f"**Compatibilidad: {percentage}%**\n"
            f"```{bar}```\n"
            f"{verdict}"
        ),
        color=color,
        timestamp=datetime.now(timezone.utc),
    )
    embed.set_footer(text=FOOTER_TEXT)
    return embed


def duel_embed(
    challenger: discord.Member,
    opponent: discord.Member,
    result_text: str,
    winner: discord.Member | None = None,
) -> discord.Embed:
    """Embed de resultado de duelo."""
    if winner is None:
        color = BOT_COLOR_WARNING
        title = "[DUELO] ¡Empate!"
    elif winner.id == challenger.id:
        color = BOT_COLOR_SUCCESS
        title = f"[DUELO] ¡{challenger.display_name} gana!"
    else:
        color = BOT_COLOR_ERROR
        title = f"[DUELO] ¡{opponent.display_name} gana!"

    embed = discord.Embed(
        title=title,
        description=result_text,
        color=color,
        timestamp=datetime.now(timezone.utc),
    )
    embed.add_field(
        name="[DUELO] Combatientes",
        value=f"{challenger.mention} vs {opponent.mention}",
        inline=False,
    )
    if winner:
        embed.set_thumbnail(url=winner.display_avatar.url)
    embed.set_footer(text=FOOTER_TEXT)
    return embed
