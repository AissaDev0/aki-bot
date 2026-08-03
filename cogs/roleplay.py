"""
Roleplay Cog — Comandos de interacción social con narrativa y flair.
"""

import random
import hashlib

import discord
import discord.ext.commands as commands

from config import BOT_COLOR, BOT_COLOR_LOVE, BOT_COLOR_ERROR
from utils.embeds import ruki_embed, error_embed, ship_embed, duel_embed
from utils.constants import ROLEPLAY_ACTIONS, DUELO_NARRATIVES


class Roleplay(commands.Cog, name="Roleplay"):
    """Comandos de interacción social y roleplay con Ruki."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot

    # ──────────────────────────────────────────────
    # Helpers
    # ──────────────────────────────────────────────
    def _is_bot(self, user: discord.Member) -> bool:
        """Check if the target is this bot."""
        return user.id == self.bot.user.id

    def _is_self(self, ctx: commands.Context, user: discord.Member) -> bool:
        """Check if the user targeted themselves."""
        return ctx.author.id == user.id

    async def _roleplay_action(
        self,
        ctx: commands.Context,
        target: discord.Member,
        action_key: str,
        emoji: str,
        verb: str,
        bot_response: str,
        self_response: str,
    ):
        """Generic handler for roleplay action commands."""
        if self._is_bot(target):
            embed = ruki_embed(
                title=f"{emoji} ¡Hey!",
                description=bot_response,
            )
            return await ctx.send(embed=embed)

        if self._is_self(ctx, target):
            embed = ruki_embed(
                title=f"{emoji} ...",
                description=self_response,
            )
            return await ctx.send(embed=embed)

        # Pick a random narrative if available
        narratives = ROLEPLAY_ACTIONS.get(action_key, [])
        narrative = random.choice(narratives) if narratives else ""

        description = f"{emoji} **{ctx.author.display_name}** {verb} **{target.display_name}**!"
        if narrative:
            description += f"\n\n*{narrative}*"

        embed = ruki_embed(title=f"{emoji} {action_key.capitalize()}", description=description)
        await ctx.send(embed=embed)

    # ──────────────────────────────────────────────
    # !abrazo @user
    # ──────────────────────────────────────────────
    @commands.command(name="abrazo", help="Dale un abrazo a alguien.")
    @commands.cooldown(1, 5, commands.BucketType.user)
    async def abrazo(self, ctx: commands.Context, target: discord.Member = None):
        if target is None:
            return await ctx.send(embed=error_embed("¿A quién quieres abrazar? Menciónalo, anda [!]"))

        await self._roleplay_action(
            ctx,
            target,
            action_key="abrazo",
            emoji="[HUG]",
            verb="le dio un abrazo a",
            bot_response="Oh... *se sonroja digitalmente* ...no le digan a nadie [!]",
            self_response="Te abrazas a ti mismo... ¿Estás bien? ¿Necesitas hablar? [?]",
        )

    # ──────────────────────────────────────────────
    # !patada @user
    # ──────────────────────────────────────────────
    @commands.command(name="patada", help="Dale una patada (amistosa) a alguien.")
    @commands.cooldown(1, 5, commands.BucketType.user)
    async def patada(self, ctx: commands.Context, target: discord.Member = None):
        if target is None:
            return await ctx.send(embed=error_embed("¿A quién quieres patear? Necesito un objetivo [!]"))

        await self._roleplay_action(
            ctx,
            target,
            action_key="patada",
            emoji="[KICK]",
            verb="le dio una patada a",
            bot_response="Intenta patearme. INTENTA. Soy un espíritu digital, genio [!]",
            self_response="Te pateas a ti mismo... Eso es un nivel de autodestrucción que hasta yo respeto [!]",
        )

    # ──────────────────────────────────────────────
    # !cafecito @user
    # ──────────────────────────────────────────────
    @commands.command(name="cafecito", help="Invita un cafecito a alguien.")
    @commands.cooldown(1, 5, commands.BucketType.user)
    async def cafecito(self, ctx: commands.Context, target: discord.Member = None):
        if target is None:
            return await ctx.send(embed=error_embed("¿Café para quién? No leo mentes... todavía [!]"))

        await self._roleplay_action(
            ctx,
            target,
            action_key="cafecito",
            emoji="[COFFEE]",
            verb="le invitó un cafecito a",
            bot_response="¿Café para mí? ...Okay, te caes un poco mejor ahora [!]",
            self_response="Te preparas un café para ti... Autocuidado, respeto eso [!]",
        )

    # ──────────────────────────────────────────────
    # !galleta @user
    # ──────────────────────────────────────────────
    @commands.command(name="galleta", help="Dale una galleta a alguien.")
    @commands.cooldown(1, 5, commands.BucketType.user)
    async def galleta(self, ctx: commands.Context, target: discord.Member = None):
        if target is None:
            return await ctx.send(embed=error_embed("¿Galleta para quién? ¡Dime! [!]"))

        await self._roleplay_action(
            ctx,
            target,
            action_key="galleta",
            emoji="[COOKIE]",
            verb="le dio una galleta a",
            bot_response="¿Una galleta? Para mí... *la acepta con desconfianza* ...está rica. NO DIGAS NADA [!]",
            self_response="Te comes tu propia galleta. Al menos tienes buen gusto [!]",
        )

    # ──────────────────────────────────────────────
    # !beso @user
    # ──────────────────────────────────────────────
    @commands.command(name="beso", help="Dale un beso a alguien.")
    @commands.cooldown(1, 5, commands.BucketType.user)
    async def beso(self, ctx: commands.Context, target: discord.Member = None):
        if target is None:
            return await ctx.send(embed=error_embed("¿A quién quieres besar? Necesito saberlo para juzgarte [!]"))

        await self._roleplay_action(
            ctx,
            target,
            action_key="beso",
            emoji="[KISS]",
            verb="le dio un beso a",
            bot_response="¡¿QUÉ?! Esto... esto no estaba en mi programación... *explota en píxeles* [!]",
            self_response="Te besas a ti mismo... Okay, eso fue raro hasta para mí [!]",
        )

    # ──────────────────────────────────────────────
    # !ship @user1 @user2
    # ──────────────────────────────────────────────
    @commands.command(name="ship", help="Calcula la compatibilidad entre dos personas.")
    @commands.cooldown(1, 5, commands.BucketType.user)
    async def ship(self, ctx: commands.Context, user1: discord.Member = None, user2: discord.Member = None):
        if user1 is None or user2 is None:
            return await ctx.send(embed=error_embed("Necesito dos personas para shippear. Menciona a ambas [!]"))

        # Deterministic compatibility: hash sorted IDs for consistent results
        pair = tuple(sorted([user1.id, user2.id]))
        seed = hashlib.md5(f"{pair[0]}-{pair[1]}".encode()).hexdigest()
        percentage = int(seed[:4], 16) % 101  # 0-100

        # Love bar (10 segments)
        filled = round(percentage / 10)
        filled = max(0, min(10, filled))

        if percentage <= 20:
            bar_emoji = "[SAD]"
            comment = "Oof... esto es más frío que mi corazón digital [!]"
        elif percentage <= 40:
            bar_emoji = "[NEUTRAL]"
            comment = "Ehh... hay potencial si entrecierras mucho los ojos [!]"
        elif percentage <= 60:
            bar_emoji = "[NEUTRAL]"
            comment = "Ni fu ni fa. Como la mayoría de mis relaciones imaginarias [!]"
        elif percentage <= 80:
            bar_emoji = "[HAPPY]"
            comment = "¡Oh! Aquí hay algo... [!]"
        else:
            bar_emoji = "[HAPPY]"
            comment = "¡CANON! Alguien escriba el fanfic YA [!]"

        bar = f"{bar_emoji} " + "▰" * filled + "▱" * (10 - filled)

        embed = ship_embed(
            user1=user1,
            user2=user2,
            percentage=percentage,
            bar=bar,
        )
        await ctx.send(embed=embed)

    # ──────────────────────────────────────────────
    # !duelo @user
    # ──────────────────────────────────────────────
    @commands.command(name="duelo", help="Reta a alguien a un duelo épico.")
    @commands.cooldown(1, 30, commands.BucketType.user)
    async def duelo(self, ctx: commands.Context, target: discord.Member = None):
        if target is None:
            return await ctx.send(embed=error_embed("¿Duelo contra quién? ¿Contra el aire? Menciona a alguien [!]"))

        if self._is_self(ctx, target):
            return await ctx.send(embed=error_embed("¿Un duelo contra ti mismo? Eso es depresión con pasos extra [!]"))

        author = ctx.author

        # Special case: dueling Ruki
        if self._is_bot(target):
            await ctx.send(
                embed=ruki_embed(
                    title="[DUELO] ¿¡Un duelo!?",
                    description="Lol, ¿quieres pelear CONMIGO? Soy literalmente inmortal... pero bueno [!]",
                )
            )
            # Ruki auto-wins most of the time (80%), but sometimes the user gets lucky
            ruki_roll = random.randint(10, 20)
            user_roll = random.randint(1, 20)

            if user_roll >= ruki_roll:
                winner, loser = author, target
                result_text = f"**{author.display_name}** sacó **{user_roll}** vs Ruki con **{ruki_roll}**.\n\n¡¿CÓMO?! ...Esto no debería ser posible. Tuviste suerte. MUCHA suerte [!]"
            else:
                winner, loser = target, author
                result_text = f"**{author.display_name}** sacó **{user_roll}** vs Ruki con **{ruki_roll}**.\n\nObviamente gané. ¿Qué esperabas? Soy Ruki [!]"
        else:
            # Normal duel - both roll d20
            author_roll = random.randint(1, 20)
            target_roll = random.randint(1, 20)

            # Handle ties by re-rolling
            while author_roll == target_roll:
                author_roll = random.randint(1, 20)
                target_roll = random.randint(1, 20)

            if author_roll > target_roll:
                winner, loser = author, target
            else:
                winner, loser = target, author

            narrative_list = DUELO_NARRATIVES.get("win", ["¡Un combate legendario!"])
            narrative = random.choice(narrative_list)
            narrative = narrative.format(winner=winner.display_name, loser=loser.display_name)

            result_text = (
                f"[DADO] **{author.display_name}**: {author_roll}  vs  **{target.display_name}**: {target_roll}\n\n"
                f"*{narrative}*\n\n"
                f"[WIN] ¡**{winner.display_name}** gana el duelo!"
            )

            # XP bonus for winner (only for non-bot winners)
            if not winner.bot:
                await self.bot.db.add_xp(winner.id, ctx.guild.id, 5)

        embed = duel_embed(
            challenger=author,
            opponent=target,
            result_text=result_text,
            winner=winner,
        )
        await ctx.send(embed=embed)

    # ──────────────────────────────────────────────
    # Error handler
    # ──────────────────────────────────────────────
    @abrazo.error
    @patada.error
    @cafecito.error
    @galleta.error
    @beso.error
    @ship.error
    @duelo.error
    async def roleplay_error(self, ctx: commands.Context, error):
        if isinstance(error, commands.CommandOnCooldown):
            await ctx.send(
                embed=error_embed(f"Tranqui, respira. Espera {error.retry_after:.1f}s más [!]"),
                delete_after=5,
            )
        elif isinstance(error, commands.MemberNotFound):
            await ctx.send(embed=error_embed("No encontré a esa persona. ¿Existe siquiera? [!]"))
        elif isinstance(error, commands.MissingRequiredArgument):
            await ctx.send(embed=error_embed("Te falta algo... como argumentos. Y quizás sentido común [!]"))
        elif isinstance(error, commands.BadArgument):
            await ctx.send(embed=error_embed("Eso no es un argumento válido. Inténtalo de nuevo, pero mejor esta vez [!]"))
        else:
            raise error


async def setup(bot: commands.Bot):
    await bot.add_cog(Roleplay(bot))
