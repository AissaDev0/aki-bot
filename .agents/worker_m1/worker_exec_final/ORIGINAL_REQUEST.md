# Original User Request

## Initial Request — 2026-07-02T12:03:32+02:00

Objective: Implement Milestone 1: DB Refactoring & Core Emojis Cleanup.

Your working directory is: /Users/aissa/Documents/bot_discord/.agents/worker_m1/worker_exec_final/

Tasks:
1. In /Users/aissa/Documents/bot_discord/utils/database.py:
   - In init_db(), create three tables if they don't exist:
     - `taught_facts` (id INTEGER PRIMARY KEY AUTOINCREMENT, guild_id INTEGER, trigger_name TEXT, response_content TEXT, created_by INTEGER, created_at TEXT DEFAULT CURRENT_TIMESTAMP, UNIQUE(guild_id, trigger_name))
     - `user_inventory` (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, guild_id INTEGER, item_type TEXT, item_value TEXT, purchased_at TEXT DEFAULT CURRENT_TIMESTAMP)
     - `mod_logs` (id INTEGER PRIMARY KEY AUTOINCREMENT, guild_id INTEGER, user_id INTEGER, moderator_id INTEGER, action TEXT, reason TEXT, timestamp TEXT DEFAULT CURRENT_TIMESTAMP)
   - Implement the following helper methods:
     - save_taught_fact(self, guild_id: int, trigger_name: str, response_content: str, created_by: int) -> None
     - get_taught_fact(self, guild_id: int, trigger_name: str) -> str | None
     - add_inventory_item(self, user_id: int, guild_id: int, item_type: str, item_value: str) -> None
     - get_user_inventory(self, user_id: int, guild_id: int) -> list[dict]
     - log_moderation(self, guild_id: int, user_id: int, moderator_id: int, action: str, reason: str) -> None
     - get_moderation_logs(self, guild_id: int, user_id: int) -> list[dict]

2. In /Users/aissa/Documents/bot_discord/cogs/profile.py:
   - Replace all calls to self.bot.db.get_rank with self.bot.db.get_user_rank.
   - Replace data.get("messages", 0) with data.get("total_messages", 0).
   - Update the profile_embed call to pass data dict and rank correctly: profile_embed(user=member, data=data, rank=rank)
   - Update the leaderboard_embed call to pass entries and guild_name: leaderboard_embed(entries=entries, guild_name=ctx.guild.name)
   - Remove ALL emojis from cogs/profile.py (e.g. 😔, 📊, 🥇, 🥈, 🥉, 🗣️).

3. In /Users/aissa/Documents/bot_discord/main.py, /Users/aissa/Documents/bot_discord/utils/constants.py, and /Users/aissa/Documents/bot_discord/utils/embeds.py:
   - Systematically strip all emojis from strings, replacing them with clean text, empty strings, or text labels (e.g., [ERROR], [OK], etc.). Ensure there are 0 emojis in these files.
   - Keep the original function/constant names (ruki_embed, RUKI_GREETINGS etc.) so as not to break other imports.
   - For progress bar block characters (▰ and ▱) in embeds.py, replace them with standard text characters like "=" and "-" to be completely safe from character/emoji issues.

4. Verification:
   - Create a verification script `verify_m1.py` that imports AkiBot, Database, Profile cog, and runs database initialization on a temporary database path. Run this script to verify everything compiles and runs with no syntax or import errors.

5. Write a handoff report to /Users/aissa/Documents/bot_discord/.agents/worker_m1/worker_exec_final/handoff.md.

MANDATORY INTEGRITY WARNING:
DO NOT CHEAT. All implementations must be genuine. DO NOT
hardcode test results, create dummy/facade implementations, or
circumvent the intended task. A Forensic Auditor will independently
verify your work. Integrity violations WILL be detected and your
work WILL be rejected.
