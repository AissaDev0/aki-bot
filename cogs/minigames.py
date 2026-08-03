"""
Minigames Cog — Minijuegos interactivos para Aki.

Comandos:
    !ahorcado  — Juego del ahorcado (adivina la palabra letra a letra)
    !trivia    — Pregunta de cultura general (con recompensa en monedas)
"""

import asyncio
import random
import discord
from discord.ext import commands
from datetime import datetime, timezone

from config import BOT_COLOR, BOT_COLOR_SUCCESS, BOT_COLOR_ERROR
from utils.embeds import ruki_embed, error_embed


# ── Banco de palabras para el ahorcado ──────────────────────────────────────
HANGMAN_WORDS = [
    ("python", "lenguaje de programacion"),
    ("discord", "plataforma de chat"),
    ("teclado", "periferico de entrada"),
    ("servidor", "maquina que aloja servicios"),
    ("internet", "red global de redes"),
    ("algoritmo", "secuencia de instrucciones"),
    ("programar", "escribir codigo"),
    ("variable", "contenedor de datos"),
    ("funcion", "bloque de codigo reutilizable"),
    ("bucle", "estructura de repeticion"),
    ("aprendiz", "el que esta aprendiendo"),
    ("database", "base de datos"),
    ("lenguaje", "sistema de comunicacion"),
    ("pantalla", "dispositivo de visualizacion"),
    ("ratones", "plural de raton informatico"),
    ("nube", "almacenamiento remoto"),
    ("codigo", "instrucciones para una maquina"),
    ("interfaz", "punto de interaccion"),
    ("binario", "sistema de dos digitos"),
    ("memoria", "almacenamiento temporal"),
]

# ── Banco de preguntas de trivia ─────────────────────────────────────────────
TRIVIA_QUESTIONS = [
    {
        "question": "En que ano fue fundada la empresa Microsoft?",
        "options": ["1972", "1975", "1980", "1968"],
        "answer": "B",
        "explanation": "Bill Gates y Paul Allen fundaron Microsoft en 1975."
    },
    {
        "question": "Cual es el lenguaje de programacion mas usado en data science?",
        "options": ["Java", "C++", "Python", "Ruby"],
        "answer": "C",
        "explanation": "Python domina el campo de la ciencia de datos por sus librerias especializadas."
    },
    {
        "question": "Que significa HTTP?",
        "options": [
            "HyperText Transfer Protocol",
            "High Tech Transfer Process",
            "HyperText Tracking Program",
            "Home Terminal Transfer Protocol"
        ],
        "answer": "A",
        "explanation": "HTTP (HyperText Transfer Protocol) es el protocolo base de la web."
    },
    {
        "question": "Cuantos bits tiene un byte?",
        "options": ["4", "16", "8", "32"],
        "answer": "C",
        "explanation": "Un byte equivale a 8 bits, unidad fundamental de datos."
    },
    {
        "question": "Quien creo el lenguaje de programacion Python?",
        "options": ["Dennis Ritchie", "Linus Torvalds", "Guido van Rossum", "James Gosling"],
        "answer": "C",
        "explanation": "Guido van Rossum creo Python en 1991."
    },
    {
        "question": "Que es un algoritmo?",
        "options": [
            "Un tipo de virus informatico",
            "Una secuencia de instrucciones para resolver un problema",
            "Un lenguaje de programacion",
            "Un componente de hardware"
        ],
        "answer": "B",
        "explanation": "Un algoritmo es un conjunto finito de pasos para resolver un problema."
    },
    {
        "question": "Que significa URL?",
        "options": [
            "Universal Reference Link",
            "Unified Resource Locator",
            "Uniform Resource Locator",
            "Universal Resource Language"
        ],
        "answer": "C",
        "explanation": "URL son las siglas de Uniform Resource Locator, la direccion de un recurso web."
    },
    {
        "question": "En que decada nacio internet (ARPANET)?",
        "options": ["1950s", "1960s", "1970s", "1980s"],
        "answer": "B",
        "explanation": "ARPANET, el predecesor de internet, fue creado en 1969 por el Departamento de Defensa de EE.UU."
    },
    {
        "question": "Cual de estos es un sistema operativo de codigo abierto?",
        "options": ["Windows 11", "macOS", "Linux", "iOS"],
        "answer": "C",
        "explanation": "Linux es de codigo abierto. Su nucleo fue creado por Linus Torvalds en 1991."
    },
    {
        "question": "Que tipo de dato almacena True o False?",
        "options": ["String", "Integer", "Float", "Boolean"],
        "answer": "D",
        "explanation": "Boolean (o bool) es el tipo de dato que puede ser True (verdadero) o False (falso)."
    },
    {
        "question": "Que significa RAM?",
        "options": [
            "Random Access Memory",
            "Read After Memory",
            "Rapid Access Module",
            "Random Array Memory"
        ],
        "answer": "A",
        "explanation": "RAM (Random Access Memory) es la memoria de acceso aleatorio, la memoria volatil del sistema."
    },
    {
        "question": "En programacion, que es un 'loop'?",
        "options": [
            "Un tipo de variable",
            "Una estructura que repite codigo",
            "Un error del programa",
            "Una funcion especial"
        ],
        "answer": "B",
        "explanation": "Un loop o bucle ejecuta un bloque de codigo repetidamente hasta que se cumple una condicion."
    },
]

# Representaciones ASCII del ahorcado (0 = vivo, 6 = muerto)
HANGMAN_STAGES = [
    "```\n  +---+\n  |   |\n      |\n      |\n      |\n      |\n=========```",
    "```\n  +---+\n  |   |\n  O   |\n      |\n      |\n      |\n=========```",
    "```\n  +---+\n  |   |\n  O   |\n  |   |\n      |\n      |\n=========```",
    "```\n  +---+\n  |   |\n  O   |\n /|   |\n      |\n      |\n=========```",
    "```\n  +---+\n  |   |\n  O   |\n /|\\  |\n      |\n      |\n=========```",
    "```\n  +---+\n  |   |\n  O   |\n /|\\  |\n /    |\n      |\n=========```",
    "```\n  +---+\n  |   |\n  O   |\n /|\\  |\n / \\  |\n      |\n=========```",
]


class Minigames(commands.Cog, name="Minigames"):
    """Minijuegos interactivos: ahorcado y trivia."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot
        # {channel_id: HangmanGame}
        self.hangman_games: dict[int, dict] = {}
        # {channel_id: True}  — bloquea trivia si ya hay una activa
        self.active_trivia: set[int] = set()

    # ── !ahorcado ────────────────────────────────────────────────────────────

    @commands.command(name="ahorcado", aliases=["hangman"],
                      help="Inicia un juego del ahorcado. Usa !letra <letra> para adivinar.")
    @commands.guild_only()
    @commands.cooldown(1, 5, commands.BucketType.channel)
    async def ahorcado(self, ctx: commands.Context):
        chan_id = ctx.channel.id

        if chan_id in self.hangman_games:
            game = self.hangman_games[chan_id]
            return await ctx.reply(
                embed=error_embed(
                    f"Ya hay un juego activo en este canal. "
                    f"Usa `!letra <letra>` para adivinar o `!rendirse` para abandonar."
                ),
                mention_author=False,
            )

        word, hint = random.choice(HANGMAN_WORDS)
        self.hangman_games[chan_id] = {
            "word": word,
            "hint": hint,
            "guessed": set(),
            "wrong": 0,
            "max_wrong": 6,
            "started_by": ctx.author.id,
        }

        masked = self._mask_word(word, set())
        embed = discord.Embed(
            title="Juego del ahorcado",
            description=(
                f"Pista: *{hint}*\n\n"
                f"Palabra: `{masked}`\n\n"
                f"{HANGMAN_STAGES[0]}\n\n"
                f"Letras usadas: ninguna\n"
                f"Vidas: 6/6\n\n"
                f"Usa `!letra <letra>` para adivinar una letra."
            ),
            color=BOT_COLOR,
            timestamp=datetime.now(timezone.utc),
        )
        embed.set_footer(text="Aki - Aprendiz Digital")
        await ctx.reply(embed=embed, mention_author=False)

    @commands.command(name="letra", aliases=["guess", "l"],
                      help="Adivina una letra en el juego del ahorcado activo.")
    @commands.guild_only()
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def letra(self, ctx: commands.Context, letra: str = None):
        chan_id = ctx.channel.id

        if chan_id not in self.hangman_games:
            return await ctx.reply(
                embed=error_embed("No hay ningun juego activo. Usa `!ahorcado` para iniciar uno."),
                mention_author=False,
            )

        if not letra or len(letra) != 1 or not letra.isalpha():
            return await ctx.reply(
                embed=error_embed("Indica solo una letra valida."),
                mention_author=False,
            )

        letra = letra.lower()
        game = self.hangman_games[chan_id]
        word = game["word"]
        guessed = game["guessed"]

        if letra in guessed:
            return await ctx.reply(
                embed=error_embed(f"La letra `{letra}` ya fue usada."),
                mention_author=False,
                delete_after=5,
            )

        guessed.add(letra)

        if letra in word:
            masked = self._mask_word(word, guessed)
            if "_" not in masked:
                # Victoria
                reward = 75
                await self.bot.db.add_coins(ctx.author.id, ctx.guild.id, reward)
                del self.hangman_games[chan_id]
                embed = discord.Embed(
                    title="Ganaste el ahorcado",
                    description=(
                        f"La palabra era **{word}** ({game['hint']}).\n\n"
                        f"{ctx.author.mention} la adivino y gana **{reward} monedas**."
                    ),
                    color=BOT_COLOR_SUCCESS,
                    timestamp=datetime.now(timezone.utc),
                )
                embed.set_footer(text="Aki - Aprendiz Digital")
                return await ctx.reply(embed=embed, mention_author=False)
            else:
                desc = (
                    f"Bien, la `{letra}` esta en la palabra.\n\n"
                    f"Palabra: `{masked}`\n\n"
                    f"{HANGMAN_STAGES[game['wrong']]}\n"
                    f"Letras usadas: {' '.join(sorted(guessed))}\n"
                    f"Vidas: {6 - game['wrong']}/6"
                )
                color = BOT_COLOR_SUCCESS
        else:
            game["wrong"] += 1
            wrong_count = game["wrong"]
            masked = self._mask_word(word, guessed)

            if wrong_count >= game["max_wrong"]:
                # Derrota
                del self.hangman_games[chan_id]
                embed = discord.Embed(
                    title="Perdiste el ahorcado",
                    description=(
                        f"{HANGMAN_STAGES[6]}\n\n"
                        f"La palabra era **{word}** ({game['hint']}).\n"
                        f"Nadie la adivino esta vez."
                    ),
                    color=BOT_COLOR_ERROR,
                    timestamp=datetime.now(timezone.utc),
                )
                embed.set_footer(text="Aki - Aprendiz Digital")
                return await ctx.reply(embed=embed, mention_author=False)

            desc = (
                f"La `{letra}` no esta en la palabra.\n\n"
                f"Palabra: `{masked}`\n\n"
                f"{HANGMAN_STAGES[wrong_count]}\n"
                f"Letras usadas: {' '.join(sorted(guessed))}\n"
                f"Vidas: {6 - wrong_count}/6"
            )
            color = BOT_COLOR_ERROR

        embed = discord.Embed(
            title="Ahorcado en curso",
            description=desc,
            color=color,
            timestamp=datetime.now(timezone.utc),
        )
        embed.set_footer(text="Aki - Aprendiz Digital")
        await ctx.reply(embed=embed, mention_author=False)

    @commands.command(name="rendirse", aliases=["surrender", "abandonar"],
                      help="Abandona el juego del ahorcado activo en el canal.")
    @commands.guild_only()
    async def rendirse(self, ctx: commands.Context):
        chan_id = ctx.channel.id
        if chan_id not in self.hangman_games:
            return await ctx.reply(
                embed=error_embed("No hay ningun juego activo en este canal."),
                mention_author=False,
            )
        game = self.hangman_games.pop(chan_id)
        embed = discord.Embed(
            title="Juego abandonado",
            description=f"La palabra era **{game['word']}** ({game['hint']}).",
            color=BOT_COLOR_ERROR,
        )
        embed.set_footer(text="Aki - Aprendiz Digital")
        await ctx.reply(embed=embed, mention_author=False)

    # ── !trivia ───────────────────────────────────────────────────────────────

    @commands.command(name="trivia",
                      help="Responde una pregunta de cultura general y gana monedas.")
    @commands.guild_only()
    @commands.cooldown(1, 15, commands.BucketType.channel)
    async def trivia(self, ctx: commands.Context):
        chan_id = ctx.channel.id

        if chan_id in self.active_trivia:
            return await ctx.reply(
                embed=error_embed("Ya hay una trivia activa en este canal. Espera a que termine."),
                mention_author=False,
            )

        self.active_trivia.add(chan_id)
        q = random.choice(TRIVIA_QUESTIONS)

        opts_text = "\n".join(
            f"**{letter})** {opt}"
            for letter, opt in zip("ABCD", q["options"])
        )

        embed = discord.Embed(
            title="Trivia",
            description=(
                f"{q['question']}\n\n"
                f"{opts_text}\n\n"
                f"Responde con A, B, C o D en los proximos **20 segundos**."
            ),
            color=BOT_COLOR,
            timestamp=datetime.now(timezone.utc),
        )
        embed.set_footer(text="Aki - Aprendiz Digital")
        await ctx.reply(embed=embed, mention_author=False)

        def check(m: discord.Message):
            return (
                m.channel.id == chan_id
                and not m.author.bot
                and m.content.upper() in ("A", "B", "C", "D")
            )

        try:
            msg = await self.bot.wait_for("message", timeout=20.0, check=check)
        except asyncio.TimeoutError:
            self.active_trivia.discard(chan_id)
            embed_timeout = discord.Embed(
                title="Tiempo agotado",
                description=(
                    f"Nadie respondio a tiempo.\n\n"
                    f"La respuesta correcta era **{q['answer']}) {q['options']['ABCD'.index(q['answer'])]}**.\n"
                    f"{q['explanation']}"
                ),
                color=BOT_COLOR_ERROR,
            )
            embed_timeout.set_footer(text="Aki - Aprendiz Digital")
            return await ctx.channel.send(embed=embed_timeout)

        self.active_trivia.discard(chan_id)
        correct = msg.content.upper() == q["answer"]
        correct_option = q["options"]["ABCD".index(q["answer"])]

        if correct:
            reward = 50
            await self.bot.db.add_coins(msg.author.id, ctx.guild.id, reward)
            result_embed = discord.Embed(
                title="Correcto",
                description=(
                    f"{msg.author.mention} ha respondido correctamente y gana **{reward} monedas**.\n\n"
                    f"La respuesta era **{q['answer']}) {correct_option}**.\n"
                    f"{q['explanation']}"
                ),
                color=BOT_COLOR_SUCCESS,
                timestamp=datetime.now(timezone.utc),
            )
        else:
            result_embed = discord.Embed(
                title="Incorrecto",
                description=(
                    f"{msg.author.mention} respondio **{msg.content.upper()}**, pero era **{q['answer']}) {correct_option}**.\n\n"
                    f"{q['explanation']}"
                ),
                color=BOT_COLOR_ERROR,
                timestamp=datetime.now(timezone.utc),
            )

        result_embed.set_footer(text="Aki - Aprendiz Digital")
        await ctx.channel.send(embed=result_embed)

    # ── Helpers ───────────────────────────────────────────────────────────────

    @staticmethod
    def _mask_word(word: str, guessed: set[str]) -> str:
        """Devuelve la palabra enmascarada, revelando las letras adivinadas."""
        return " ".join(c if c in guessed else "_" for c in word)

    # ── Error handlers ────────────────────────────────────────────────────────

    @ahorcado.error
    @trivia.error
    async def minigames_error(self, ctx: commands.Context, error):
        if isinstance(error, commands.CommandOnCooldown):
            await ctx.reply(
                embed=error_embed(f"Espera {error.retry_after:.1f}s antes de usar esto de nuevo."),
                mention_author=False,
                delete_after=5,
            )
        else:
            raise error


async def setup(bot: commands.Bot):
    await bot.add_cog(Minigames(bot))
