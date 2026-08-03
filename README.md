# 🤖 Aki — Bot de Discord con personalidad

Bot de Discord en **Python** (`discord.py`) con una personalidad de aprendiz curioso. Incluye sistema de niveles/XP, economía virtual, minijuegos, moderación y conversación con IA vía una API compatible con OpenAI.

---

## ✨ Características

- 🧠 **Conversación con IA**: personalidad "aprendiz curioso" usando una API de inferencia compatible con OpenAI (sin emojis en las respuestas).
- 📈 **Sistema de niveles y XP**: los usuarios ganan XP por mensajes con cooldown.
- 💰 **Economía virtual**: recompensa diaria (`!diario`), tienda de títulos/roles y saldo (`!tienda`).
- 🎮 **Minijuegos interactivos**: ahorcado (`!ahorcado`), trivia con botones (`!trivia`) y duelo RPG por turnos (`!duelo`).
- 🛡️ **Moderación**: comandos `!kick`, `!ban`, `!warn` con registro en base de datos.
- 🗂️ **Memoria persistente**: recuerda hechos del usuario y respuestas aprendidas.
- 🚫 **Zero emojis**: todas las respuestas generadas (embeds, errores, texto IA) contienen exactamente 0 emojis.

## 🚀 Instalación

```bash
# 1. Clona el repositorio
git clone https://github.com/AissaDev0/aki-bot.git
cd aki-bot

# 2. Crea y activa un entorno virtual
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# 3. Instala dependencias
pip install -r requirements.txt

# 4. Configura tu token y API
cp .env.example .env
# Rellena BOT_TOKEN y, opcionalmente, API_KEY/API_BASE_URL/API_MODEL

# 5. Ejecuta el bot
python main.py
```

## ⚙️ Configuración (`.env`)

| Variable | Descripción |
|----------|-------------|
| `BOT_TOKEN` | Token del bot de Discord. |
| `API_KEY` | API key para la personalidad IA (compatible OpenAI). |
| `API_BASE_URL` | URL base de inferencia. |
| `API_MODEL` | Modelo de LLM a usar. |

## 🗂️ Estructura

```
main.py               # Punto de entrada
config.py             # Configuración (token, prefijo, API)
cogs/
├── personality.py    # Conversación con IA
├── leveling.py       # XP y niveles
├── economy.py        # Economía virtual
├── entertainment.py  # Minijuegos
├── minigames.py      # Juegos adicionales
├── admin.py          # Moderación
├── profile.py        # Perfiles y tienda
└── roleplay.py       # Comandos de rol
utils/
├── database.py       # Capa SQLite (asíncrona)
├── embeds.py         # Embeds (sin emojis)
├── cooldowns.py      # Gestión de cooldowns
└── constants.py      # Constantes del bot
prompts/              # Prompts del sistema de personalidad
```

## ⚠️ Seguridad

- El archivo `.env` **no** se sube (está en `.gitignore`).
- El token y la API key se leen siempre desde variables de entorno.

---

**Hecho con ❤️ por [AissaDev0](https://github.com/AissaDev0)**
