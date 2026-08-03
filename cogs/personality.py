"""
Personality Cog — El alma de DiDo.

Maneja respuestas reactivas utilizando la API de Anthropic (Claude)
para generar conversaciones sarcásticas, irónicas y dinámicas.
Mantiene memoria local de los canales y lee el estado de ánimo (mood) de la DB.
"""

import os
import time
import random
from collections import defaultdict
import discord
from discord.ext import commands, tasks
from openai import AsyncOpenAI

from config import BOT_PREFIX, BOT_NAME, BOT_COLOR, API_BASE_URL, API_KEY, API_MODEL
from utils.database import Database
from utils.embeds import ruki_embed
from utils.constants import MOODS

# Inicializar cliente de OpenAI compatible con la API personalizada
openai_client = AsyncOpenAI(
    api_key=API_KEY,
    base_url=API_BASE_URL
)

# Cooldown / interaction constants
INTERJECTION_CHANCE = 0.05          # 5 %
INTERJECTION_COOLDOWN = 300         # 5 minutos por canal
MOOD_INTERACTION_THRESHOLD = 10     # Interacciones antes de subir mood
MOOD_IDLE_SECONDS = 1800            # 30 min inactivo -> 'aburrida'


class Personality(commands.Cog):
    """Hace que DiDo cobre vida mediante conversaciones dinámicas con IA."""

    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

        # Historial de conversación por canal: {channel_id: [{"role": "user"|"assistant", "content": "..."}]}
        self.histories: dict[int, list[dict]] = defaultdict(list)

        # {guild_id: int} — interacciones acumuladas
        self.interaction_counts: dict[int, int] = defaultdict(int)
        # {guild_id: float} — timestamp de la última interacción
        self.last_interaction: dict[int, float] = defaultdict(float)
        # {channel_id: float} — cooldown de interrupción
        self.interjection_cooldowns: dict[int, float] = defaultdict(float)

        self.mood_decay_loop.start()

    def cog_unload(self) -> None:
        self.mood_decay_loop.cancel()

    # ── Mood helpers ─────────────────────────────────────────────────────

    async def _bump_mood(self, guild_id: int) -> None:
        """Incrementa los puntos de ánimo cada MOOD_INTERACTION_THRESHOLD interacciones."""
        self.interaction_counts[guild_id] += 1
        self.last_interaction[guild_id] = time.time()

        if self.interaction_counts[guild_id] >= MOOD_INTERACTION_THRESHOLD:
            self.interaction_counts[guild_id] = 0
            await self.bot.db.add_mood_points(guild_id, 5)

    @tasks.loop(minutes=5)
    async def mood_decay_loop(self) -> None:
        """Cambia el humor hacia 'aburrida' en servidores inactivos."""
        now = time.time()
        for guild in self.bot.guilds:
            last = self.last_interaction.get(guild.id, 0)
            if last and (now - last) >= MOOD_IDLE_SECONDS:
                await self.bot.db.set_mood(guild.id, "aburrida")

    @mood_decay_loop.before_loop
    async def before_mood_decay(self) -> None:
        await self.bot.wait_until_ready()

    # ── AI Response Generation ───────────────────────────────────────────

    async def _generate_ai_response(
        self, user_prompt: str, channel_id: int, guild_id: int,
        author_name: str, user_id: int = 0,
        message: discord.Message = None
    ) -> str:
        """Llama a la API de inferencia para generar una respuesta con la personalidad de Aki."""
        import datetime

        # 1. Leer el system prompt
        try:
            with open("prompts/system_prompt.txt", "r", encoding="utf-8") as f:
                system_instruction = f.read()
        except Exception:
            system_instruction = "Eres Aki, un bot aprendiz de Discord. Nunca uses emojis."

        # 2. Contexto del servidor y momento actual
        now = datetime.datetime.now()
        hora = now.strftime("%H:%M")
        dia_semana = ["lunes", "martes", "miercoles", "jueves", "viernes", "sabado", "domingo"][now.weekday()]
        if 6 <= now.hour < 14:
            momento = "manana"
        elif 14 <= now.hour < 21:
            momento = "tarde"
        else:
            momento = "noche"

        guild_name = message.guild.name if message and message.guild else "el servidor"
        channel_name = message.channel.name if message and hasattr(message.channel, "name") else "general"

        context_block = (
            f"\n\n[CONTEXTO ACTUAL]\n"
            f"- Servidor: {guild_name}\n"
            f"- Canal: #{channel_name}\n"
            f"- Hora: {hora} ({momento} del {dia_semana})\n"
        )

        # 3. Estado de animo
        mood_data = await self.bot.db.get_mood(guild_id)
        mood_name = mood_data.get("mood", "neutral") if mood_data else "neutral"
        mood_points = mood_data.get("mood_points", 50) if mood_data else 50
        context_block += (
            f"- Tu humor ahora mismo: {mood_name} ({mood_points}/100)\n"
            f"Ajusta ligeramente tu tono segun tu humor. Si estas de buen humor, se un poco mas expresivo."
            f" Si estas aburrido, muestra algo de apatia amistosa."
        )
        system_instruction += context_block

        # 4. Perfil del usuario (nivel, XP, datos conocidos)
        if user_id:
            try:
                user_data = await self.bot.db.get_user(user_id, guild_id)
                if user_data:
                    nivel = user_data.get("level", 1)
                    xp = user_data.get("xp", 0)
                    mensajes = user_data.get("total_messages", 0)
                    profile_block = (
                        f"\n\n[PERFIL DE {author_name.upper()}]\n"
                        f"- Nivel: {nivel} | XP: {xp} | Mensajes totales: {mensajes}\n"
                    )
                    # Solo comenta el nivel si es relevante para el contexto, no siempre
                    if nivel >= 10:
                        profile_block += f"- Es un miembro veterano del servidor. Tratalo con algo mas de familiaridad.\n"
                    elif nivel <= 2:
                        profile_block += f"- Es bastante nuevo. Se especialmente bienvenido sin ser pesado.\n"
                    system_instruction += profile_block
            except Exception:
                pass

            # 5. Memoria del usuario
            try:
                facts = await self.bot.db.get_user_facts(user_id, guild_id, limit=10)
                if facts:
                    facts_text = "\n".join(f"- {f}" for f in facts)
                    system_instruction += (
                        f"\n[LO QUE RECUERDAS SOBRE {author_name.upper()}]\n"
                        f"{facts_text}\n"
                        f"Usa este conocimiento de forma NATURAL, sin decir 'segun mis registros' ni nada similar."
                        f" Simplemente actua como si lo supieras porque te lo contaron."
                    )
            except Exception:
                pass

        # 6. Historial de conversacion (ventana deslizante)
        history = self.histories[channel_id]
        formatted_prompt = f"[{author_name}]: {user_prompt}"
        history.append({"role": "user", "content": formatted_prompt})

        # Mantener ultimos 20 mensajes (10 pares usuario/bot)
        if len(history) > 20:
            history = history[-20:]
            self.histories[channel_id] = history

        # 7. Llamada a la API
        try:
            messages = [{"role": "system", "content": system_instruction}] + list(history)
            response = await openai_client.chat.completions.create(
                model=API_MODEL,
                messages=messages,
                max_tokens=200,
                temperature=0.85,
            )
            answer = response.choices[0].message.content.strip()
            # Eliminar emojis residuales por si acaso
            import re
            answer = re.sub(
                r"[\U0001F000-\U0001FFFF\U00002600-\U000027BF\U00002702-\U000027B0]+",
                "", answer
            ).strip()
        except Exception as e:
            print(f"[ERROR API] {e}")
            answer = "Ha habido un error de conexion. Intentalo de nuevo."

        history.append({"role": "assistant", "content": answer})

        # 8. Extraccion de hechos del usuario
        if user_id and user_prompt:
            await self._maybe_save_fact(user_id, guild_id, author_name, user_prompt)

        return answer

    async def _maybe_save_fact(self, user_id: int, guild_id: int, author_name: str, message: str) -> None:
        """Detecta y guarda hechos del usuario con heuristico mejorado."""
        lower = message.lower()

        # Patrones de auto-revelacion personal
        triggers = [
            "me llamo ", "mi nombre es ", "me dicen ",
            "tengo ", "soy de ", "vivo en ", "soy ",
            "me gusta ", "me encanta ", "me mola ",
            "odio ", "no soporto ", "me cae mal ",
            "trabajo en ", "trabajo de ", "trabajo como ",
            "estudio ", "estoy estudiando ", "hago ",
            "mi color favorito", "mi musica favorita", "mi peli favorita",
            "juego a ", "mi juego favorito", "me gusta jugar",
            "tengo un ", "tengo una ", "mi ",
        ]

        for trigger in triggers:
            if trigger in lower:
                # Solo guardar si el mensaje tiene contenido util y no es demasiado largo
                if 10 <= len(message) <= 150:
                    fact = f"{author_name} dijo: {message}"
                    try:
                        # Evitar duplicados aproximados
                        existing = await self.bot.db.get_user_facts(user_id, guild_id, limit=20)
                        # Comprobar si ya tenemos algo muy similar
                        normalized = message.lower().strip()
                        already_known = any(
                            normalized in (ex.lower() if ex else "") or
                            (ex.lower() if ex else "") in normalized
                            for ex in (existing or [])
                        )
                        if not already_known:
                            await self.bot.db.add_user_fact(user_id, guild_id, fact)
                    except Exception:
                        pass
                break

    # ── Listener ─────────────────────────────────────────────────────────

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message) -> None:
        # Ignorar bots
        if message.author.bot:
            return

        # Ignorar DMs
        if message.guild is None:
            return

        content = message.content.strip()
        lower_content = content.lower()
        guild_id = message.guild.id
        chan_id = message.channel.id

        is_trigger = False
        user_prompt = ""

        # 1. Comprobar si empieza por !aki
        if lower_content.startswith("!aki "):
            is_trigger = True
            user_prompt = content[5:].strip()
        elif lower_content == "!aki":
            is_trigger = True
            user_prompt = "hola"
        # 2. Comprobar si le mencionan
        elif self.bot.user in message.mentions:
            is_trigger = True
            user_prompt = content.replace(f"<@{self.bot.user.id}>", "").strip()
        # 3. Comprobar si responden a un mensaje de Aki
        elif message.reference and message.reference.resolved:
            ref = message.reference.resolved
            if isinstance(ref, discord.Message) and ref.author == self.bot.user:
                is_trigger = True
                user_prompt = content

        # ── Ejecución de la conversación ──
        if is_trigger:
            await self.bot.db.log_command(message.author.id, guild_id, "chat_aki")
            await self._bump_mood(guild_id)

            async with message.channel.typing():
                response = await self._generate_ai_response(
                    user_prompt=user_prompt,
                    channel_id=chan_id,
                    guild_id=guild_id,
                    author_name=message.author.display_name,
                    user_id=message.author.id,
                    message=message,
                )
            
            await message.reply(response, mention_author=False)
            return

        # ── Interrupción aleatoria (5% chance en canales activos) ──
        # Solo interrumpe si el mensaje no es un comando común (que empieza con !)
        if not content.startswith(BOT_PREFIX):
            now = time.time()
            if (
                random.random() < INTERJECTION_CHANCE
                and (now - self.interjection_cooldowns.get(chan_id, 0)) >= INTERJECTION_COOLDOWN
            ):
                self.interjection_cooldowns[chan_id] = now
                async with message.channel.typing():
                    context = f"El usuario {message.author.display_name} acaba de decir: '{content}' en el chat. Metete en la conversacion de forma directa y sin adornos, como si llevaras rato escuchando."
                    response = await self._generate_ai_response(
                        user_prompt=context,
                        channel_id=chan_id,
                        guild_id=guild_id,
                        author_name="System_Context",
                        message=message,
                    )
                await message.channel.send(response)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Personality(bot))
