# Handoff Report — Codebase Analysis & Refactor Recommendations (Ruki to Aki)

## 1. Observation
We conducted a comprehensive, read-only analysis of the Discord bot codebase. The following direct observations were made:

### A. Database Schema (`utils/database.py`)
The current database initialization in `Database.init_db()` is:
```python
30:         await self.db.execute("""
31:             CREATE TABLE IF NOT EXISTS users (
32:                 user_id INTEGER,
33:                 guild_id INTEGER,
34:                 xp INTEGER DEFAULT 0,
35:                 level INTEGER DEFAULT 1,
36:                 total_messages INTEGER DEFAULT 0,
37:                 last_xp_time REAL DEFAULT 0,
38:                 streak_days INTEGER DEFAULT 0,
39:                 last_active TEXT,
40:                 title TEXT DEFAULT 'Aldeano 🏠',
41:                 created_at TEXT DEFAULT CURRENT_TIMESTAMP,
42:                 PRIMARY KEY (user_id, guild_id)
43:             )
44:         """)
45: 
46:         await self.db.execute("""
47:             CREATE TABLE IF NOT EXISTS bot_mood (
48:                 guild_id INTEGER PRIMARY KEY,
49:                 mood TEXT DEFAULT 'neutral',
50:                 mood_points INTEGER DEFAULT 50,
51:                 last_updated TEXT DEFAULT CURRENT_TIMESTAMP
52:             )
53:         """)
54: 
55:         await self.db.execute("""
56:             CREATE TABLE IF NOT EXISTS command_logs (
57:                 id INTEGER PRIMARY KEY AUTOINCREMENT,
58:                 user_id INTEGER,
59:                 guild_id INTEGER,
60:                 command TEXT,
61:                 timestamp TEXT DEFAULT CURRENT_TIMESTAMP
62:             )
63:         """)
```
There are no tables for user memories/facts, taught triggers/responses, economy transactions, or moderation logs. The `users` table lacks columns for currency and daily reward tracking.

### B. Emojis and Zero Emojis Constraint
Emojis are present throughout the following files:
*   **`main.py`**:
    *   Line 45: `name="tu server con 👀 | !help"`
    *   Line 71: `print(f"  🎭 {BOT_NAME} está en línea!")`
    *   Line 92: `💀` in `CommandNotFound` response
    *   Line 96: `😤` in `CommandOnCooldown` response
    *   Line 102: `💀` in `MissingRequiredArgument` response
    *   Line 106: `💀` in `MissingPermissions` response
    *   Line 110: `👀` in `NotOwner` response
    *   Line 128: `title="🎭 Ayuda de Aki"`
    *   Lines 142–148: `"Personality": "🎭"`, `"Leveling": "📊"`, `"Entertainment": "🎲"`, `"Roleplay": "💫"`, `"Profile": "🎴"`, `"Admin": "🛠️"`, default `"📌"`
    *   Lines 158, 182, 202: `set_footer(text="🎭 Aki • Aprendiz Digital")`
    *   Line 164: `title="📖 !{command.qualified_name}"`
    *   Line 165: `description=command.help or "Sin descripción. Misterioso, ¿no? 👀"`
    *   Line 172: `name="🏷️ Aliases"`
    *   Line 180: `name="📝 Uso"`
    *   Line 188: `title="📂 {cog.qualified_name}"`
    *   Line 207: `title="❌ Error"`
    *   Line 208: `description=f"{error}\n\nUsa !help para ver los comandos disponibles 💀"`
*   **`utils/constants.py`**: Contains dozens of emojis in `LEVEL_TITLES`, `MOODS`, `RUKI_GREETINGS`, `RUKI_FAREWELLS`, `RUKI_INSULT_RESPONSES`, `RUKI_BORED_LINES`, `RUKI_LEVELUP_MESSAGES`, `EIGHT_BALL_RESPONSES`, `MIMIR_RESPONSES`, `DUELO_NARRATIVES`, and `ROLEPLAY_ACTIONS`.
*   **`utils/embeds.py`**:
    *   Line 19: `FOOTER_TEXT = "🎭 Ruki • Espíritu Digital"`
    *   Line 54: `footer += f" • {MOODS[mood]['emoji']} {mood.capitalize()}"`
    *   Line 76: `title="🎴 Perfil de {user.display_name}"`
    *   Line 84: `name="🏷️ Título"`
    *   Line 89: `name="📊 Nivel"`
    *   Line 94: `name="🏆 Rank"`
    *   Line 99: `name="✨ XP"`
    *   Line 104: `name="💬 Mensajes"`
    *   Line 109: `name="🔥 Racha"`
    *   Line 114: `name="📈 Progreso"`
    *   Line 128: `title="🎉 ¡LEVEL UP!"`
    *   Line 131: `name="🏷️ Nuevo título"`
    *   Line 145: `medals = {1: "🥇", 2: "🥈", 3: "🥉"}`
    *   Line 162: `title="🏆 Leaderboard — {guild_name}"`
    *   Line 174: `title="❌ Oops..."`
    *   Line 207: `title="💘 Ship: ..."`
    *   Lines 192–204: Verdict lines contain `💖`, `💕`, `💛`, `💔`, `🚫`, `💀`
    *   Lines 229, 232, 235, 244: `⚔️` in duel outcomes and combatants fields.
*   **`cogs/admin.py`**: Emojis used in embed titles, success/error descriptions (`✅`, `✨`, `❌`, `📊`, `🏠`, `👥`, `⏱️`, `📡`, `🐍`, `📦`, `🧩`, `📨`, `😤`, `🗑️`, `👀`, `💤`), and confirmation reactions (`✅`, `❌`) used in `!limpiar`.
*   **`cogs/entertainment.py`**: Emojis in command success statements, dada error messages, `!mimir` time commentaries, coin flips, and `!humor` progress bar (`😤▰▰▰▰▰▱▱▱▱▱😊`).
*   **`cogs/personality.py`**: Mood emojis used to build `mood_prompt` (lines 96–104) and inserted into the system instructions. API error response uses `💀` (line 130).
*   **`cogs/profile.py`**: Error emojis `😔`, leaderboard medals, search emojis `🗣️`, and level output emojis `📊`.
*   **`cogs/roleplay.py`**: Emojis representing actions passed into `_roleplay_action` (e.g. `🤗`, `👢`, `☕`, `🍪`, `💋`, `💔`, `💛`, `🧡`, `❤️‍🔥`, `🔥`, `💕`, `⚔️`, `🏆`, `🎲`).

### C. Character Profile & Personality API Integration
*   The character profile is stored in `prompts/system_prompt.txt` and defines **Aki** as a friendly, curious learning apprentice bot with strict instructions regarding emojis:
    ```
    18: [REGLA DE EMOJIS CRÍTICA]
    19: ▸ Emojis: NUNCA utilices emojis. Está estrictamente prohibido usar cualquier emoji (como 📝, 💡, 👀, etc.) en tus respuestas. Tus mensajes deben tener exactamente 0 emojis.
    ```
*   `cogs/personality.py` performs custom inference against `https://inference.do-ai.run/v1` using model `gemma-4-31B-it` via:
    ```python
    121:             messages = [{"role": "system", "content": system_instruction}] + history
    122:             response = await openai_client.chat.completions.create(
    123:                 model=API_MODEL,
    124:                 messages=messages,
    125:                 max_tokens=250
    126:             )
    ```
    Currently, there is no retrieval or injection of long-term database-backed facts. In-memory channel history (`self.histories[channel_id]`) is lost upon bot reboots.

### D. Existing Cogs Structure and Critical Mismatches
*   **Admin**: Commands `reload`, `status`, `setmood`, `say`, `limpiar`.
*   **Leveling**: Passively awards randomly 15-25 XP (defined in `config.py`) per message with a 60-second cooldown.
*   **Entertainment**: Commands `dado`, `8ball`, `mimir`, `humor`, `animar`, `moneda`.
*   **Personality**: Listens to mentions, replies, and `!aki` prompts to generate AI conversations.
*   **Profile**: Commands `perfil`, `top`, `nivel`.
*   **Roleplay**: Commands `abrazo`, `patada`, `cafecito`, `galleta`, `beso`, `ship`, `duelo` (simple RNG d20 duel).
*   **Critical Bugs Observed in `cogs/profile.py`**:
    *   **Invalid rank method**: `rank = await self.bot.db.get_rank(member.id, ctx.guild.id)` (line 66) and `invoker_rank = await self.bot.db.get_rank(ctx.author.id, ctx.guild.id)` (line 117). However, the actual method in `utils/database.py` is named `get_user_rank`. This throws an `AttributeError`.
    *   **Wrong field name for message count**: `data.get("messages", 0)` (line 61). However, the schema column is `total_messages`.
    *   **Mismatched `profile_embed` call**: Calls `profile_embed(user=member, level=level, xp=xp, ...)` (line 68). However, the signature in `utils/embeds.py` is `def profile_embed(user: discord.Member, data: dict, rank: int)`. This throws a `TypeError`.
    *   **Mismatched `leaderboard_embed` call**: Calls `leaderboard_embed(guild_name=ctx.guild.name, rows=rows)` (line 128). However, the signature in `utils/embeds.py` is `def leaderboard_embed(entries: list[dict], guild_name: str)`. This throws a `TypeError`.

---

## 2. Logic Chain
1. **Database Refactoring Needs**:
   * Since R1 requires storing user facts and preferences permanently, R2 requires storing triggers and definitions for `!enseñar`, R3 requires coins and item purchases, and R5 requires tracking kicks, bans, and warns, we must create specialized database tables.
   * Modifying the existing `Database.init_db()` method is necessary to initialize these tables and add `coins` and `last_daily_claim` columns to the `users` table.

2. **Zero Emoji Enforcement**:
   * Emojis are hardcoded in string constants, helper commands, embed layouts, error handlers, and prompt constructors.
   * To satisfy the zero-emoji constraint, we must systematically replace every emoji with structured text formatting (e.g. `[i]`, `[ERROR]`, `[OK]`) or remove them entirely.
   * `cogs/personality.py` appends `mood_emoji` directly to the system instructions. This must be cleaned up to use purely text-based descriptions (e.g., `(Estado: Feliz)`).

3. **Memory Injection for Gemma**:
   * To implement long-term user memory, facts stored in the `user_memories` table must be queried when a conversation is triggered in `cogs/personality.py`.
   * Formatting these facts into a text-only summary block (e.g. `[MEMORIAS SOBRE EL USUARIO]:\n- Hecho 1`) and prepending/appending it to the system prompt will allow Gemma-4-31B-it to sutilely reference past context.
   * To dynamically extract facts from conversation, a lightweight background task can feed the user's message history to the model with a instructions string to extract key facts (e.g., "Extract user preferences, names, or goals into short sentences, else return NONE") and store them in the DB.

4. **Broken Commands Fixes**:
   * The mismatches between `cogs/profile.py` and `utils/database.py`/`utils/embeds.py` will cause immediate crashes on `!perfil` and `!top`.
   * Fixing the argument types, changing `get_rank` to `get_user_rank`, and referencing `total_messages` instead of `messages` is required before these cogs can function.

5. **Minigame & Moderation Architectures**:
   * `!ahorcado` requires tracking sessions by `channel_id` using an in-memory game state object.
   * `!trivia` should use interactive Discord button UI elements (`discord.ui.View`) with standard text labels, which aligns with the zero emoji constraint, instead of emoji reactions.
   * `!duelo` must transition from a basic RNG roll to a turn-based combat loop utilizing button clicks, updating HP values (stored dynamically or tracked in a session class) and showing ASCII progress bars.
   * `!kick`, `!ban`, and `!warn` must verify administrator permissions, perform API actions, and insert logs into a new SQLite moderation table.

---

## 3. Caveats
*   **External API Dependability**: We assumed the custom model endpoint `https://inference.do-ai.run/v1` and the model `gemma-4-31B-it` are active, operational, and support system messages/completions correctly.
*   **Database Migration**: Adding columns like `coins` to an existing table in SQLite requires `ALTER TABLE` or rebuilding the table. We assume that a fresh database creation or run-time table alterations can be safely implemented.
*   **Performance Impact**: Querying the database for user facts on every single message to Aki adds a minor I/O latency, but using `aiosqlite` keeps this operation non-blocking.

---

## 4. Conclusion
The bot refactoring from Ruki (sarcastic) to Aki (curious apprentice) is currently incomplete and contains critical syntax/runtime errors. Specifically, `cogs/profile.py` is broken due to multiple signature and parameter mismatches. Satisfying the zero emojis constraint requires modifying all files (`main.py`, `cogs/*.py`, `utils/*.py`) to strip hardcoded emojis. 

Implementing the virtual economy, memory injection, teaching system, moderation tools, and interactive minigames requires a restructured SQLite schema and a series of cog logic rewrites.

### Recommendations & Draft Specifications

#### A. Database Schema Modifications (Add to `utils/database.py`)
```sql
-- 1. Modify or rebuild 'users' table to add:
-- coins INTEGER DEFAULT 0
-- last_daily_claim TEXT

-- 2. Create User Memories Table:
CREATE TABLE IF NOT EXISTS user_memories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    guild_id INTEGER,
    fact TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- 3. Create Teaching System Table:
CREATE TABLE IF NOT EXISTS taught_facts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    guild_id INTEGER,
    trigger_name TEXT,
    response_content TEXT,
    created_by INTEGER,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(guild_id, trigger_name)
);

-- 4. Create User Purchases Table (Economy):
CREATE TABLE IF NOT EXISTS user_inventory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    guild_id INTEGER,
    item_type TEXT, -- 'title' or 'role'
    item_value TEXT, -- e.g., 'Heroe'
    purchased_at TEXT DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, guild_id, item_value)
);

-- 5. Create Moderation Logs Table:
CREATE TABLE IF NOT EXISTS mod_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    guild_id INTEGER,
    user_id INTEGER,
    moderator_id INTEGER,
    action TEXT, -- 'WARN', 'KICK', 'BAN'
    reason TEXT,
    timestamp TEXT DEFAULT CURRENT_TIMESTAMP
);
```

#### B. API Memory Injection Implementation (for `cogs/personality.py`)
```python
# During AI response generation:
user_id = message.author.id
guild_id = message.guild.id

# 1. Retrieve user memories from database
memories = await self.bot.db.get_user_memories(user_id, guild_id)
memory_context = ""
if memories:
    memory_list = "\n".join(f"- {m['fact']}" for m in memories)
    memory_context = (
        f"\n\n[DATOS QUE RECUERDAS DEL USUARIO CON EL QUE HABLAS]\n"
        f"{memory_list}\n"
        f"Utiliza esta información si es pertinente para el tema de conversación actual, "
        f"sin forzarla. NUNCA menciones que los leiste de una base de datos."
    )

# 2. Append memory context to system_instruction
system_instruction += memory_context
```

#### C. Minigame Implementation Layouts
1.  **Ahorcado (Hangman)**:
    *   Create a session object representing the game state (word, guessed letters, incorrect letters, remaining guesses).
    *   Draw the game state using text and basic Unicode block lines instead of emojis.
    *   Create a Cog listener checking for single character entries in the active channel.
2.  **Trivia**:
    *   Define multiple-choice questions stored in a local list or JSON file.
    *   Instantiate a custom `discord.ui.View` with 4 `discord.ui.Button`s (A, B, C, D) representing the choices.
    *   Verify if the clicking user matches the initiator, check correctness, add coins to database, and update UI.
3.  **RPG Duel**:
    *   Build a class `DueloSession` maintaining state for Challenger HP (100) and Opponent HP (100).
    *   Use buttons for turn actions: `Atacar`, `Ataque Fuerte`, `Curar`, `Defender`.
    *   Render health bars using plain Unicode blocks (e.g. `[||||||....]`) to adhere to the zero-emoji rule.

#### D. Moderation Commands Layout (Add to `cogs/admin.py` or new `cogs/moderation.py`)
*   Implement `!warn <member> [reason]`, `!kick <member> [reason]`, and `!ban <member> [reason]`.
*   Ensure all actions require guild permissions (`kick_members` or `ban_members`).
*   Log the action immediately to `mod_logs` in the SQLite database.

---

## 5. Verification Method
1.  **Verify Database initialization**:
    *   Initialize database using Python REPL:
        ```python
        import asyncio
        from utils.database import Database
        db = Database("data/test.db")
        asyncio.run(db.init_db())
        ```
    *   Verify created tables using SQLite3 CLI:
        ```bash
        sqlite3 data/test.db ".schema"
        ```
2.  **Verify Command Signatures & fix Profile commands**:
    *   Update `cogs/profile.py` to fix parameter passing to `profile_embed` and `leaderboard_embed`.
    *   Execute bot launch using:
        ```bash
        python main.py
        ```
    *   Trigger `!perfil` and `!top` commands in Discord testing channel to verify zero crashes occur.
3.  **Verify Emoji Removal**:
    *   Validate that any output message or embed contains exactly 0 emojis by searching the output texts.
