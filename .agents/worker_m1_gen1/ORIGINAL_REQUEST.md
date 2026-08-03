# Original User Request

## Initial Request — 2026-07-02T01:25:29+02:00

You are a Worker agent.
Your working directory is: /Users/aissa/Documents/bot_discord/.agents/worker_m1_gen1/
Your objective is to implement Milestone 1 of the Aki Discord Bot:

1. DB Refactoring:
   - Modify /Users/aissa/Documents/bot_discord/utils/database.py to add:
     - `user_memories` table: id (INTEGER PRIMARY KEY AUTOINCREMENT), user_id (INTEGER), guild_id (INTEGER), fact (TEXT), created_at (TEXT DEFAULT CURRENT_TIMESTAMP).
     - `taught_facts` table: id (INTEGER PRIMARY KEY AUTOINCREMENT), guild_id (INTEGER), trigger_name (TEXT), response_content (TEXT), created_by (INTEGER), created_at (TEXT DEFAULT CURRENT_TIMESTAMP).
     - `user_inventory` table: id (INTEGER PRIMARY KEY AUTOINCREMENT), user_id (INTEGER), guild_id (INTEGER), item_type (TEXT), item_value (TEXT), purchased_at (TEXT DEFAULT CURRENT_TIMESTAMP).
     - `mod_logs` table: id (INTEGER PRIMARY KEY AUTOINCREMENT), guild_id (INTEGER), user_id (INTEGER), moderator_id (INTEGER), action (TEXT), reason (TEXT), timestamp (TEXT DEFAULT CURRENT_TIMESTAMP).
     - Add `coins` (INTEGER DEFAULT 0) and `last_daily_claim` (TEXT) columns to the existing `users` table. Make sure to handle database schema migrations/upgrades if the database already exists or tables need modification, or safely rebuild the tables. Ensure this migration is done safely inside `init_db` by checking if columns already exist in `users` (using PRAGMA table_info) and using ALTER TABLE if they are missing.
     - Add these DB helper methods:
       - `get_user_memories(self, user_id: int, guild_id: int) -> list[dict]`: returns memories for user/guild as list of dicts.
       - `save_user_memory(self, user_id: int, guild_id: int, fact: str) -> None`: inserts memory.
       - `get_taught_fact(self, guild_id: int, trigger_name: str) -> str | None`: returns response_content for taught fact trigger.
       - `save_taught_fact(self, guild_id: int, trigger_name: str, response_content: str, created_by: int) -> None`: inserts/replaces taught fact trigger.
       - `get_balance(self, user_id: int, guild_id: int) -> int`: returns user coins balance (ensure user exists first).
       - `update_balance(self, user_id: int, guild_id: int, amount: int) -> int`: adds/subtracts coins balance, returns new balance (ensure user exists first).
       - `log_moderation(self, guild_id: int, user_id: int, moderator_id: int, action: str, reason: str) -> None`: inserts mod log.
     - Remove the emoji 🏠 from the default title in `utils/database.py` (i.e. change 'Aldeano 🏠' to just 'Aldeano').

2. Core Emojis Cleanup:
   - Systematically remove/replace all emojis from:
     - main.py
     - utils/constants.py
     - utils/embeds.py
     - cogs/admin.py
     - cogs/entertainment.py
     - cogs/personality.py
     - cogs/profile.py
     - cogs/roleplay.py
   - Ensure that every message, embed title, field name, description, response, status, log, or confirmation contains exactly 0 emojis. Replace them with plain text indicators (e.g., `[INFO]`, `[ERROR]`, `[OK]`, `[!]`) or remove them entirely.

3. Fix Profile Cog Bugs:
   - Fix critical mismatches and errors in cogs/profile.py:
     - Change database rank method calls from `get_rank` to `get_user_rank`.
     - Use `total_messages` instead of `messages` to read the user's message count.
     - Correct the signature and parameter calls to `profile_embed` (which requires `user`, `data`, and `rank`) and `leaderboard_embed` (which requires `entries` and `guild_name`).

4. Verification:
   - Ensure the database initializes correctly with the new schema.
   - Run compilation checks (`python3 -m py_compile main.py cogs/*.py utils/*.py`) to ensure everything compiles.
   - Write a verification script `test_db.py` to verify the DB migrations and functions, and run it using run_command to verify it works.
   - Start the bot briefly (or verify imports/syntax/loading) using run_command to ensure it starts with no syntax or import errors.
   - Write your handoff report to /Users/aissa/Documents/bot_discord/.agents/worker_m1/handoff.md detailing what was changed and the test/compilation results.

MANDATORY INTEGRITY WARNING:
DO NOT CHEAT. All implementations must be genuine. DO NOT hardcode test results, create dummy/facade implementations, or circumvent the intended task. A Forensic Auditor will independently verify your work. Integrity violations WILL be detected and your work WILL be rejected.
