"""
Entertainment Cog — Comandos de diversión con la personalidad de Ruki.
"""

import random
import asyncio
from datetime import datetime

import discord
from discord.ext import commands

from config import BOT_COLOR, BOT_COLOR_ERROR, BOT_COLOR_WARNING
from utils.embeds import ruki_embed, error_embed
from utils.constants import EIGHT_BALL_RESPONSES, MIMIR_RESPONSES, MOODS


class Entertainment(commands.Cog, name="Entertainment"):
    """Comandos de entretenimiento y diversión con Ruki."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot

    # ──────────────────────────────────────────────
    # !dado [caras]
    # ──────────────────────────────────────────────
    @commands.command(name="dado", help="Lanza un dado. Por defecto 6 caras (máx 1000).")
    @commands.cooldown(1, 3, commands.BucketType.user)
    async def dado(self, ctx: commands.Context, caras: int = 6):
        if caras < 2:
            return await ctx.send(embed=error_embed("Un dado de menos de 2 caras... ¿eso es un papel? [!]"))
        if caras > 1000:
            return await ctx.send(embed=error_embed("Más de 1000 caras... ¿estás tirando un globo terráqueo? [!]"))

        result = random.randint(1, caras)

        # Commentary based on result
        if result == 1:
            comment = "Oof, eso dolió [!] Mínimo posible. RIP."
        elif result == caras:
            comment = "¡ÉPICO! [!] ¡Resultado máximo! ¿Hiciste trampa? [!]"
        elif result <= caras * 0.2:
            comment = "Meh... casi tan bajo como mis expectativas sobre ti [!]"
        elif result >= caras * 0.8:
            comment = "¡Nada mal! Casi impresionante. *Casi.* [!]"
        else:
            comment = random.choice([
                "Normal. Como tú. Sin ofender... bueno, un poco sí [!]",
                "Podría ser peor. También podría ser mejor. La vida, ¿no? [!]",
                "Meh, resultado del montón. Siguiente. [!]",
                "Ni fu ni fa. Como tu suerte en general [!]",
            ])

        embed = ruki_embed(
            title="[DADO] Tirada de dado",
            description=(
                f"*Ruki lanza el dado con estilo...*\n\n"
                f"**Dado de {caras} caras**\n"
                f"# ¡**{result}**!\n\n"
                f"{comment}"
            ),
        )
        await ctx.send(embed=embed)

    # ──────────────────────────────────────────────
    # !8ball <pregunta>
    # ──────────────────────────────────────────────
    @commands.command(name="8ball", help="Hazle una pregunta a la bola mágica de Ruki.")
    @commands.cooldown(1, 3, commands.BucketType.user)
    async def eight_ball(self, ctx: commands.Context, *, pregunta: str = None):
        if not pregunta:
            return await ctx.send(embed=error_embed("¿Me preguntas... nada? Necesito una pregunta, genio [!]"))

        response = random.choice(EIGHT_BALL_RESPONSES)

        embed = ruki_embed(
            title="[BOLA8] La Bola Mágica de Ruki",
            description=(
                f"**Pregunta:** {pregunta}\n\n"
                f"*Ruki mira fijamente la bola de cristal...*\n\n"
                f"[BOLA8] **{response}**"
            ),
        )
        await ctx.send(embed=embed)

    # ──────────────────────────────────────────────
    # !mimir
    # ──────────────────────────────────────────────
    @commands.command(name="mimir", help="¿Debería ir a dormir?")
    @commands.cooldown(1, 3, commands.BucketType.user)
    async def mimir(self, ctx: commands.Context):
        now = datetime.now()
        hour = now.hour

        response = random.choice(MIMIR_RESPONSES)

        # Time-aware context
        if 0 <= hour < 6:
            time_comment = "Son las **{}:{}** de la madrugada. SÍ, a mimir. AHORA. [!]".format(
                hour, f"{now.minute:02d}"
            )
        elif 6 <= hour < 12:
            time_comment = "Es de mañana... ¿ya quieres dormir? Acabas de despertar (probablemente) [!]"
        elif 12 <= hour < 18:
            time_comment = "Es plena tarde. Aguanta un poco más, campeón [!]"
        elif 18 <= hour < 22:
            time_comment = "Todavía es temprano... pero respeto tu energía de abuelito [!]"
        else:
            time_comment = "Ya es de noche. Mimir es una opción válida. *Quizás.* [!]"

        embed = ruki_embed(
            title="[MIMIR] ¿Hora de mimir?",
            description=(
                f"*Ruki consulta el reloj existencial...*\n\n"
                f"{time_comment}\n\n"
                f"[SLEEP] **{response}**"
            ),
        )
        await ctx.send(embed=embed)

    # ──────────────────────────────────────────────
    # !humor
    # ──────────────────────────────────────────────
    @commands.command(name="humor", help="Consulta el humor actual de Ruki.")
    @commands.cooldown(1, 3, commands.BucketType.user)
    async def humor(self, ctx: commands.Context):
        mood_data = await self.bot.db.get_mood(ctx.guild.id)
        mood_name = mood_data.get("mood", "neutral") if mood_data else "neutral"
        mood_points = mood_data.get("mood_points", 50) if mood_data else 50

        mood_info = MOODS.get(mood_name, MOODS.get("neutral", {"emoji": "[NEUTRAL]", "description": "Normal..."}))
        emoji = mood_info.get("emoji", "[NEUTRAL]")
        description = mood_info.get("description", "Sin definir...")

        # Build mood bar (10 segments)
        filled = round(mood_points / 10)
        filled = max(0, min(10, filled))
        bar = "[IRRITATED]" + "▰" * filled + "▱" * (10 - filled) + "[HAPPY]"

        embed = ruki_embed(
            title=f"Estado emocional de Ruki {emoji}",
            description=(
                f"**Humor:** {mood_name.capitalize()}\n"
                f"**Estado:** {description}\n\n"
                f"**Nivel de ánimo:**\n{bar} ({mood_points}/100)"
            ),
        )
        await ctx.send(embed=embed)

    # ──────────────────────────────────────────────
    # !animar
    # ──────────────────────────────────────────────
    @commands.command(name="animar", help="Intenta animar a Ruki.")
    @commands.cooldown(1, 300, commands.BucketType.user)  # 5 min cooldown
    async def animar(self, ctx: commands.Context):
        mood_data = await self.bot.db.get_mood(ctx.guild.id)
        mood_points = mood_data.get("mood_points", 50) if mood_data else 50

        boost = random.randint(5, 15)
        new_points = min(100, mood_points + boost)
        await self.bot.db.set_mood_points(ctx.guild.id, new_points)

        # Response based on current mood level
        if mood_points >= 80:
            response = "Ya estoy bien, pesado [!]... pero gracias [!]"
        elif mood_points >= 50:
            response = "Hmm... eso ayudó un poco, supongo [!]"
        elif mood_points >= 30:
            response = "Okay... quizás sonreí un poco. QUIZÁS. [!]"
        else:
            response = "No me vas a comprar con amabilidad... *se calma un poco* [!]"

        embed = ruki_embed(
            title="[HEART] Intento de ánimo",
            description=(
                f"*{ctx.author.display_name} intenta animar a Ruki...*\n\n"
                f"{response}\n\n"
                f"*(Ánimo: {mood_points} → {new_points} | +{boost})*"
            ),
        )
        await ctx.send(embed=embed)

    # ──────────────────────────────────────────────
    # !moneda
    # ──────────────────────────────────────────────
    @commands.command(name="moneda", help="Lanza una moneda al aire.")
    @commands.cooldown(1, 3, commands.BucketType.user)
    async def moneda(self, ctx: commands.Context):
        # Send initial animation message
        msg = await ctx.send("[MONEDA] *Ruki lanza la moneda al aire...*")
        await asyncio.sleep(1.5)

        result = random.choice(["Cara", "Cruz"])
        emoji = "[CARA]" if result == "Cara" else "[CRUZ]"

        comments = {
            "Cara": [
                "¡Cara! Como la que pones cuando pierdes [!]",
                "¡Cara! La suerte te sonríe... por ahora [!]",
                "Cara. Interesante. *Anota en su libreta digital* [!]",
            ],
            "Cruz": [
                "¡Cruz! Eso fue anticlimax total [!]",
                "Cruz. Reza lo que sepas... o no, da igual [!]",
                "¡Cruz! El destino ha hablado. Y no te quiere mucho [!]",
            ],
        }

        comment = random.choice(comments[result])

        embed = ruki_embed(
            title="[MONEDA] Lanzamiento de moneda",
            description=(
                f"*La moneda gira en el aire...*\n\n"
                f"# {emoji} ¡**{result}**!\n\n"
                f"{comment}"
            ),
        )
        await msg.edit(content=None, embed=embed)

    # ──────────────────────────────────────────────
    # Error handler
    # ──────────────────────────────────────────────
    @dado.error
    @eight_ball.error
    @mimir.error
    @humor.error
    @animar.error
    @moneda.error
    async def entertainment_error(self, ctx: commands.Context, error):
        if isinstance(error, commands.CommandOnCooldown):
            await ctx.send(
                embed=error_embed(f"Tranqui, respira. Espera {error.retry_after:.1f}s más [!]"),
                delete_after=5,
            )
        elif isinstance(error, commands.BadArgument):
            await ctx.send(embed=error_embed("Eso no es un argumento válido. Inténtalo de nuevo, pero mejor esta vez [!]"))
        else:
            raise error


async def setup(bot: commands.Bot):
    await bot.add_cog(Entertainment(bot))
