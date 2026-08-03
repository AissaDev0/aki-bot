# Project: Aki Discord Bot

## Architecture
Aki is a feature-rich Discord bot with a curious learning apprentice personality. It is built in Python using the `discord.py` framework and an asynchronous SQLite database (`aiosqlite`).

### Component Design
- **Bot Core (`main.py`)**: Entry point of the bot. Initializes intents, connects to database, loads cogs, and manages global command errors.
- **Database Manager (`utils/database.py`)**: Implements database interactions with SQLite. Houses tables for users, economy, memories, taught facts, inventory, and mod logs.
- **AI Conversation Cog (`cogs/personality.py`)**: Connects to the custom LLM inference API to generate conversations with the Aki apprentice persona. Integrates user facts retrieval and memory extraction.
- **Virtual Economy Cog (`cogs/economy.py` or updated `cogs/profile.py`)**: Implements daily rewards, title/role shop, and balance tracking.
- **Interactive Minigames Cog (`cogs/entertainment.py` or new `cogs/games.py`)**: Implements hangman (`!ahorcado`), trivia quiz with buttons (`!trivia`), and turn-based RPG duel (`!duelo`) with zero emojis.
- **Moderation Tools Cog (`cogs/admin.py` or new `cogs/moderation.py`)**: Implements kick, ban, and warn commands, which write to a DB moderation logging table.
- **Zero Emojis Enforcer**: Universal constraint verifying that all bot-generated messages (embeds, error messages, AI texts) contain exactly 0 emojis.

---

## Milestones

| # | Name | Scope | Dependencies | Status |
|---|------|-------|-------------|--------|
| 1 | DB Refactor & Core Emoji Clean | Update DB schemas, strip all emojis from main.py/embeds.py/constants.py, and fix profile.py bugs | None | IN_PROGRESS |
| 2 | Conversation & Memory (R1) | Implement long-term fact injection and automatic fact extraction in personality chat | M1 | PLANNED |
| 3 | Teaching System (R2) | Implement trigger/response database and `!enseñar` / trigger queries | M2 | PLANNED |
| 4 | Virtual Economy System (R3) | Implement `!diario`, balance database columns, and `!tienda` shop | M1 | PLANNED |
| 5 | Interactive Minigames (R4) | Implement hangman (`!ahorcado`), trivia button UI (`!trivia`), and duel button loop (`!duelo`) | M4 | PLANNED |
| 6 | Moderation Tools (R5) | Implement admin commands (`!kick`, `!ban`, `!warn`) and auto-logging to database | M1 | PLANNED |
| 7 | E2E Testing & Hardening | E2E test validation (Tiers 1-4) and adversarial testing (Tier 5) | TEST_READY.md | PLANNED |

---

## Code Layout
- `main.py`: Main entry point.
- `config.py`: Configuration variables (token, prefix, API endpoint/key/model).
- `requirements.txt`: Project dependencies.
- `cogs/`: Extension modules:
  - `personality.py`: AI conversation system.
  - `admin.py` & `moderation.py`: Moderation and admin logs.
  - `profile.py` & `economy.py`: Economy, profiles, shop, level/XP.
  - `entertainment.py` & `games.py`: Minigames and entertainment.
- `utils/`:
  - `database.py`: SQLite db interactions.
  - `embeds.py`: Formatted Discord Embeds (zero emojis).
  - `constants.py`: Constants for the bot (responses, prices, colors).
- `prompts/`:
  - `system_prompt.txt`: Persona system prompt for Gemma.
- `.agents/`: Agent logs, plans, and coordination handoffs.

---

## Interface Contracts
### AI Inference Contract
- Endpoint: `https://inference.do-ai.run/v1`
- Model: `gemma-4-31B-it`
- Format: OpenAI Compatible Chat Completion
- Emojis: Strictly 0 emojis in the generated response content.

### Database Interface Contract
- `get_user_memories(user_id, guild_id) -> list[dict]`: List of user facts.
- `save_user_memory(user_id, guild_id, fact) -> None`: Inserts fact into DB.
- `get_taught_fact(guild_id, trigger_name) -> str | None`: Retrieves taught fact definition.
- `save_taught_fact(guild_id, trigger_name, response_content, created_by) -> None`: Saves taught fact.
- `get_balance(user_id, guild_id) -> int`: Retrieves coin balance.
- `update_balance(user_id, guild_id, amount) -> int`: Changes coin balance.
- `log_moderation(guild_id, user_id, moderator_id, action, reason) -> None`: Logs warn/kick/ban.
