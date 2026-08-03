"""
Ruki — Bot de Discord con Personalidad
Espíritu digital sarcástico-cariñoso.

Entry point: carga cogs, inicializa DB y cooldowns, maneja eventos globales.
"""

import os
import sys
from datetime import datetime, timezone

import discord
from discord.ext import commands

from config import BOT_TOKEN, BOT_PREFIX, BOT_NAME, BOT_COLOR
from utils.database import Database
from utils.cooldowns import CooldownManager

# ─── Intents ─────────────────────────────────────────────────────────────
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

# ─── Lista de cogs a cargar ──────────────────────────────────────────────
INITIAL_COGS = [
    "cogs.personality",
    "cogs.leveling",
    "cogs.entertainment",
    "cogs.roleplay",
    "cogs.profile",
    "cogs.admin",
    "cogs.economy",
    "cogs.minigames",
]


class AkiBot(commands.Bot):
    """Subclase del bot con setup personalizado."""

    def __init__(self) -> None:
        super().__init__(
            command_prefix=BOT_PREFIX,
            intents=intents,
            help_command=AkiHelp(),
            activity=discord.Activity(
                type=discord.ActivityType.watching,
                name="tu server con [!] | !help",
            ),
            status=discord.Status.online,
        )
        self.db = Database()
        self.cooldowns = CooldownManager()
        self.start_time: datetime | None = None

    async def setup_hook(self) -> None:
        """Se ejecuta antes de conectar. Carga la DB y los cogs."""
        # Inicializar base de datos
        await self.db.init_db()
        print(f"[OK] Base de datos inicializada")

        # Cargar cogs
        for cog in INITIAL_COGS:
            try:
                await self.load_extension(cog)
                print(f"  [OK] Cog cargado: {cog}")
            except Exception as e:
                print(f"  [ERROR] Error cargando {cog}: {e}")

    async def on_ready(self) -> None:
        """Se ejecuta cuando el bot se conecta a Discord."""
        self.start_time = datetime.now(timezone.utc)
        print(f"\n{'═' * 50}")
        print(f"  [BOT] {BOT_NAME} está en línea!")
        print(f"  [CONN] Conectada como: {self.user} (ID: {self.user.id})")
        print(f"  [GUILDS] Servidores: {len(self.guilds)}")
        print(f"  [COGS] Cogs cargados: {len(self.cogs)}")
        print(f"  [LATENCY] Latencia: {round(self.latency * 1000)}ms")
        print(f"  [PYTHON] Python: {sys.version.split()[0]}")
        print(f"  [DISCORD] discord.py: {discord.__version__}")
        print(f"{'═' * 50}\n")

    async def on_command_error(self, ctx: commands.Context, error) -> None:
        """Manejo global de errores con personalidad de Ruki."""
        # Ignorar errores ya manejados por cogs
        if hasattr(ctx.command, "on_error"):
            return
        if hasattr(ctx.cog, "cog_command_error"):
            return

        if isinstance(error, commands.CommandNotFound):
            # Ruki no conoce ese comando — respuesta sutil
            await ctx.send(
                f"¿`{ctx.invoked_with}`? Ese comando no existe. "
                f"Prueba con `!help` antes de inventar cosas [!]"
            )
        elif isinstance(error, commands.CommandOnCooldown):
            await ctx.send(
                f"Tranqui, respira. Espera **{error.retry_after:.1f}s** más [!]",
                delete_after=5,
            )
        elif isinstance(error, commands.MissingRequiredArgument):
            await ctx.send(
                f"Te falta el argumento `{error.param.name}`. "
                f"Usa `!help {ctx.command}` si no sabes cómo [!]"
            )
        elif isinstance(error, commands.MissingPermissions):
            await ctx.send(
                "Lol, no tienes permisos para eso. Nice try tho [!]"
            )
        elif isinstance(error, commands.NotOwner):
            await ctx.send(
                "Solo mi creador puede hacer eso. Tú no eres mi creador... ¿o sí? [!]"
            )
        else:
            # Error inesperado — loguear pero no crashear
            print(f"[ERROR] Error inesperado en {ctx.command}: {error}")

    async def close(self) -> None:
        """Limpieza al apagar el bot."""
        await self.db.close()
        await super().close()


class AkiHelp(commands.HelpCommand):
    """Comando de ayuda personalizado con estilo Aki."""

    async def send_bot_help(self, mapping) -> None:
        """Ayuda general — lista de todas las categorías."""
        embed = discord.Embed(
            title="[HELP] Ayuda de Aki",
            description=(
                "*Soy Aki, un bot aprendiz con muchas ganas de aprender. "
                "Aquí tienes mis comandos:*\n\n"
                "Usa `!help <comando>` para más detalles sobre un comando específico."
            ),
            color=BOT_COLOR,
            timestamp=datetime.now(timezone.utc),
        )

        for cog, cmds in mapping.items():
            filtered = await self.filter_commands(cmds, sort=True)
            if filtered:
                cog_name = cog.qualified_name if cog else "General"
                emoji_map = {
                    "Personality": "Conversacion",
                    "Leveling": "Niveles",
                    "Entertainment": "Entretenimiento",
                    "Roleplay": "Roleplay",
                    "Profile": "Perfil",
                    "Admin": "Admin",
                    "Economy": "Economia",
                    "Minigames": "Minijuegos",
                }
                emoji = emoji_map.get(cog_name, "[INFO]")
                cmd_list = " ".join(f"`!{c.name}`" for c in filtered)
                embed.add_field(
                    name=f"{emoji} {cog_name}",
                    value=cmd_list,
                    inline=False,
                )

        embed.set_footer(text="[BOT] Aki • Aprendiz Digital")
        await self.get_destination().send(embed=embed)

    async def send_command_help(self, command) -> None:
        """Ayuda de un comando específico."""
        embed = discord.Embed(
            title=f"[HELP] `!{command.qualified_name}`",
            description=command.help or "Sin descripción. Misterioso, ¿no? [!]",
            color=BOT_COLOR,
            timestamp=datetime.now(timezone.utc),
        )

        if command.aliases:
            embed.add_field(
                name="[INFO] Aliases",
                value=", ".join(f"`!{a}`" for a in command.aliases),
                inline=False,
            )

        usage = f"!{command.qualified_name}"
        if command.signature:
            usage += f" {command.signature}"
        embed.add_field(name="[INFO] Uso", value=f"`{usage}`", inline=False)

        embed.set_footer(text="[BOT] Aki • Aprendiz Digital")
        await self.get_destination().send(embed=embed)

    async def send_cog_help(self, cog) -> None:
        """Ayuda de una categoría de comandos."""
        embed = discord.Embed(
            title=f"[HELP] {cog.qualified_name}",
            description=cog.description or "Sin descripción.",
            color=BOT_COLOR,
            timestamp=datetime.now(timezone.utc),
        )

        filtered = await self.filter_commands(cog.get_commands(), sort=True)
        for cmd in filtered:
            embed.add_field(
                name=f"`!{cmd.name}`",
                value=cmd.help or "—",
                inline=True,
            )

        embed.set_footer(text="[BOT] Aki • Aprendiz Digital")
        await self.get_destination().send(embed=embed)

    async def send_error_message(self, error) -> None:
        embed = discord.Embed(
            title="[ERROR] Error",
            description=f"{error}\n\nUsa `!help` para ver los comandos disponibles [!]",
            color=0xE74C3C,
        )
        await self.get_destination().send(embed=embed)


# ─── Ejecución ───────────────────────────────────────────────────────────

def main():
    if not BOT_TOKEN:
        print("[ERROR] ERROR: No se encontró BOT_TOKEN en el archivo .env")
        print("   Copia tu token de https://discord.com/developers/applications")
        print("   y pégalo en el archivo .env como: BOT_TOKEN=tu_token_aqui")
        sys.exit(1)

    bot = AkiBot()
    bot.run(BOT_TOKEN)


if __name__ == "__main__":
    main()
