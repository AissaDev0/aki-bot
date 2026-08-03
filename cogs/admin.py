"""
Admin Cog — Comandos de administración del bot (solo owners).
"""

import sys
import platform
from datetime import datetime, timezone

import discord
from discord.ext import commands

from config import BOT_COLOR, BOT_COLOR_SUCCESS, BOT_COLOR_ERROR, BOT_COLOR_WARNING, OWNER_IDS
from utils.embeds import ruki_embed, error_embed
from utils.constants import MOODS


class Admin(commands.Cog, name="Admin"):
    """Comandos de administración y gestión del bot (solo owners)."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot

    # ──────────────────────────────────────────────
    # !reload <cog>
    # ──────────────────────────────────────────────
    @commands.command(name="reload", help="Recarga un cog específico.")
    @commands.is_owner()
    async def reload(self, ctx: commands.Context, cog: str = None):
        if cog is None:
            return await ctx.send(embed=error_embed("¿Qué cog quieres recargar? Dame un nombre [!]"))

        cog_path = f"cogs.{cog}"
        try:
            await self.bot.reload_extension(cog_path)
            embed = ruki_embed(
                title="[OK] Cog recargado",
                description=f"Cog `{cog}` recargado correctamente.\n\n*Ruki actualizada y lista para el caos [!]*",
                color=BOT_COLOR_SUCCESS,
            )
            await ctx.send(embed=embed)
        except commands.ExtensionNotLoaded:
            # Try loading it instead
            try:
                await self.bot.load_extension(cog_path)
                embed = ruki_embed(
                    title="[OK] Cog cargado",
                    description=f"Cog `{cog}` no estaba cargado, así que lo cargué. De nada [!]",
                    color=BOT_COLOR_SUCCESS,
                )
                await ctx.send(embed=embed)
            except Exception as e:
                await ctx.send(embed=error_embed(f"[ERROR] Error cargando `{cog}`: ```{e}```"))
        except Exception as e:
            await ctx.send(embed=error_embed(f"[ERROR] Error recargando `{cog}`: ```{e}```"))

    # ──────────────────────────────────────────────
    # !status
    # ──────────────────────────────────────────────
    @commands.command(name="status", help="Muestra el panel de estado del bot.")
    @commands.is_owner()
    async def status(self, ctx: commands.Context):
        # Uptime calculation
        uptime = "Desconocido"
        if hasattr(self.bot, "start_time") and self.bot.start_time:
            delta = datetime.now(timezone.utc) - self.bot.start_time
            hours, remainder = divmod(int(delta.total_seconds()), 3600)
            minutes, seconds = divmod(remainder, 60)
            uptime = f"{hours}h {minutes}m {seconds}s"

        # Stats from DB
        stats = await self.bot.db.get_stats(ctx.guild.id) if hasattr(self.bot.db, "get_stats") else {}
        total_users = stats.get("total_users", "N/A")

        latency = round(self.bot.latency * 1000, 1)
        guilds_count = len(self.bot.guilds)

        embed = ruki_embed(
            title="[STATS] Panel de Estado — Ruki",
            description="*Estado actual del sistema digital de Ruki*",
            color=BOT_COLOR,
        )
        embed.add_field(name="[GUILDS] Servidores", value=f"`{guilds_count}`", inline=True)
        embed.add_field(name="[USERS] Usuarios (DB)", value=f"`{total_users}`", inline=True)
        embed.add_field(name="[UPTIME] Uptime", value=f"`{uptime}`", inline=True)
        embed.add_field(name="[LATENCY] Latencia", value=f"`{latency}ms`", inline=True)
        embed.add_field(name="[PYTHON] Python", value=f"`{platform.python_version()}`", inline=True)
        embed.add_field(name="[DISCORD] discord.py", value=f"`{discord.__version__}`", inline=True)

        cogs_loaded = ", ".join(f"`{name}`" for name in self.bot.cogs) or "Ninguno"
        embed.add_field(name="[COGS] Cogs cargados", value=cogs_loaded, inline=False)

        await ctx.send(embed=embed)

    # ──────────────────────────────────────────────
    # !setmood <mood>
    # ──────────────────────────────────────────────
    @commands.command(name="setmood", help="Cambia el humor de Ruki manualmente.")
    @commands.is_owner()
    async def setmood(self, ctx: commands.Context, mood: str = None):
        if mood is None:
            available = ", ".join(f"`{m}`" for m in MOODS.keys())
            return await ctx.send(
                embed=error_embed(f"¿Qué humor? Opciones disponibles:\n{available}")
            )

        mood = mood.lower()
        if mood not in MOODS:
            available = ", ".join(f"`{m}`" for m in MOODS.keys())
            return await ctx.send(
                embed=error_embed(f"Humor `{mood}` no existe. Opciones:\n{available}")
            )

        await self.bot.db.set_mood(ctx.guild.id, mood)
        mood_info = MOODS[mood]
        emoji = mood_info.get("emoji", "[NEUTRAL]")

        embed = ruki_embed(
            title=f"[MOOD] Humor actualizado {emoji}",
            description=f"Humor de Ruki cambiado a: **{mood.capitalize()}** {emoji}\n\n*Cambio de personalidad forzado... eso es ético, ¿no? [!]*",
            color=BOT_COLOR_WARNING,
        )
        await ctx.send(embed=embed)

    # ──────────────────────────────────────────────
    # !say <channel> <message>
    # ──────────────────────────────────────────────
    @commands.command(name="say", help="Haz que Ruki diga algo en un canal.")
    @commands.is_owner()
    async def say(self, ctx: commands.Context, channel: discord.TextChannel = None, *, message: str = None):
        if channel is None:
            return await ctx.send(embed=error_embed("¿En qué canal? Menciónalo [!]"))
        if message is None:
            return await ctx.send(embed=error_embed("¿Qué quieres que diga? No soy adivina [!]"))

        try:
            await channel.send(message)
            # Delete the command message to keep it clean
            try:
                await ctx.message.delete()
            except discord.Forbidden:
                pass
            # Confirm silently
            await ctx.send(
                embed=ruki_embed(
                    title="[SEND] Mensaje enviado",
                    description=f"Mensaje enviado a {channel.mention} [!]",
                    color=BOT_COLOR_SUCCESS,
                ),
                delete_after=5,
            )
        except discord.Forbidden:
            await ctx.send(embed=error_embed(f"No tengo permisos para enviar mensajes en {channel.mention} [!]"))

    # ──────────────────────────────────────────────
    # !limpiar <number>
    # ──────────────────────────────────────────────
    @commands.command(name="limpiar", help="Elimina mensajes del canal (máx 100).")
    @commands.is_owner()
    @commands.has_permissions(manage_messages=True)
    @commands.bot_has_permissions(manage_messages=True)
    async def limpiar(self, ctx: commands.Context, cantidad: int = None):
        if cantidad is None:
            return await ctx.send(embed=error_embed("¿Cuántos mensajes? Dame un número [!]"))

        if cantidad < 1 or cantidad > 100:
            return await ctx.send(embed=error_embed("Tiene que ser entre 1 y 100 mensajes. No te pases [!]"))

        # Confirmation via text
        confirm_msg = await ctx.send(
            embed=ruki_embed(
                title="[CLEAN] Confirmar limpieza",
                description=(
                    f"¿Eliminar **{cantidad}** mensajes de {ctx.channel.mention}?\n\n"
                    f"Escribe **confirmar** para proceder o **cancelar** para anular.\n"
                    f"*Tienes 15 segundos.*"
                ),
                color=BOT_COLOR_WARNING,
            )
        )

        def check(message):
            return (
                message.author == ctx.author
                and message.channel == ctx.channel
                and message.content.lower().strip() in ("confirmar", "cancelar")
            )

        try:
            msg = await self.bot.wait_for("message", timeout=15.0, check=check)

            if msg.content.lower().strip() == "confirmar":
                await confirm_msg.delete()
                try:
                    await msg.delete()
                except Exception:
                    pass
                deleted = await ctx.channel.purge(limit=cantidad + 2)  # +2 to include command and confirmation message
                result_msg = await ctx.send(
                    embed=ruki_embed(
                        title="[CLEAN] Limpieza completada",
                        description=f"Se eliminaron **{len(deleted) - 2}** mensajes. Puf, desaparecidos [!]",
                        color=BOT_COLOR_SUCCESS,
                    )
                )
                # Auto-delete confirmation after 3 seconds
                await result_msg.delete(delay=3)
            else:
                await confirm_msg.edit(
                    embed=ruki_embed(
                        title="[CLEAN] Limpieza cancelada",
                        description="Okay, no borro nada. Los mensajes viven otro día [!]",
                        color=BOT_COLOR_WARNING,
                    )
                )
                try:
                    await msg.delete()
                except Exception:
                    pass
        except Exception:
            await confirm_msg.edit(
                embed=ruki_embed(
                    title="[TIME] Tiempo agotado",
                    description="No respondiste a tiempo. Limpieza cancelada [!]",
                    color=BOT_COLOR_WARNING,
                )
            )

    # ──────────────────────────────────────────────
    # Global error handler for Admin cog
    # ──────────────────────────────────────────────
    async def cog_command_error(self, ctx: commands.Context, error):
        """Global error handler for all Admin commands."""
        if isinstance(error, commands.NotOwner):
            await ctx.send(
                embed=error_embed("Solo mi creador puede hacer eso. Tú no eres mi creador... ¿o sí? [!]")
            )
        elif isinstance(error, commands.MissingPermissions):
            missing = ", ".join(error.missing_permissions)
            await ctx.send(
                embed=error_embed(f"Lol, no tienes permisos para eso. Nice try tho [!]\n*Falta: {missing}*")
            )
        elif isinstance(error, commands.BotMissingPermissions):
            missing = ", ".join(error.missing_permissions)
            await ctx.send(
                embed=error_embed(f"Yo tampoco tengo permisos para eso... dile al admin [!]\n*Falta: {missing}*")
            )
        elif isinstance(error, commands.CommandOnCooldown):
            await ctx.send(
                embed=error_embed(f"Tranqui, respira. Espera {error.retry_after:.1f}s más [!]"),
                delete_after=5,
            )
        elif isinstance(error, commands.MissingRequiredArgument):
            await ctx.send(
                embed=error_embed("Te falta algo... como argumentos. Y quizás sentido común [!]")
            )
        elif isinstance(error, commands.BadArgument):
            await ctx.send(
                embed=error_embed("Eso no es un argumento válido. Inténtalo de nuevo, pero mejor esta vez [!]")
            )
        elif isinstance(error, commands.ChannelNotFound):
            await ctx.send(
                embed=error_embed("Ese canal no existe. ¿Te lo inventaste? [!]")
            )
        else:
            raise error


async def setup(bot: commands.Bot):
    await bot.add_cog(Admin(bot))
