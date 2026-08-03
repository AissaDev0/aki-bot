# Milestone 1 Codebase Exploration & Analysis Report

## Observation

### 1. Database Schema (`utils/database.py`)
Direct inspection of `utils/database.py` reveals the current schema consists of:
- `users` table (lines 31-43) with columns: `user_id`, `guild_id`, `xp`, `level`, `total_messages`, `last_xp_time`, `streak_days`, `last_active`, `title`, `created_at`.
- `bot_mood` table (lines 47-53).
- `command_logs` table (lines 56-63).

Missing tables and columns from the interface contract are:
- Tables: `user_memories`, `taught_facts`, `user_inventory`, `mod_logs`.
- Columns on `users` table: `coins` (INTEGER DEFAULT 0) and `last_daily_claim` (TEXT).
- The default value for `title` column of the `users` table is `'Aldeano 🏠'`, which contains an emoji.

### 2. Core Emojis Cleanup
Running the python scanner across `main.py`, `utils/constants.py`, `utils/embeds.py`, and the cogs directory showed **261+ emoji occurrences**. Significant locations:
- `main.py` lines 2, 45, 57, 63, 65, 71-77, 92, 96, 102, 106, 110, 114, 128, 143-148, 150, 158, 164, 165, 172, 180, 182, 188, 202, 207, 208, 218.
- `utils/constants.py` contains bulk tables for `LEVEL_TITLES`, `MOODS`, greetings, farewells, insults, bored lines, and roleplay actions containing emojis on almost every single line.
- `utils/embeds.py` lines 19, 76, 84, 89, 94, 99, 104, 109, 114, 128, 131, 145, 162, 174, 192, 195, 198, 201, 204, 207, 229, 232, 235, 244.

### 3. Profile Cog Bugs (`cogs/profile.py`)
- **AttributeError**: Line 66 and 117 call `self.bot.db.get_rank(...)`, but the actual method in `utils/database.py` is `get_user_rank(self, user_id: int, guild_id: int)`.
- **Logic bug**: Line 61 reads messages using `data.get("messages", 0)`. The database column name is `total_messages`.
- **TypeError (profile_embed)**: Lines 68-78 call `profile_embed` passing numerous individual arguments (`user`, `level`, `xp`, `next_xp`, `progress`, `title`, `rank`, `messages`, `member_since`). However, `profile_embed`'s definition in `utils/embeds.py` (lines 59-61) accepts exactly 3 arguments: `user`, `data`, and `rank`.
- **TypeError (leaderboard_embed)**: Line 128 calls `leaderboard_embed` passing `guild_name` and `rows`. The actual definition in `utils/embeds.py` (lines 141-143) accepts `entries` and `guild_name`.

---

## Logic Chain

1. **Database Refactoring**:
   - The tables must be added during `init_db()` in `utils/database.py`.
   - Adding columns `coins` and `last_daily_claim` to `users` must be done dynamically inside `init_db` (using try-except block on `ALTER TABLE` to avoid crashes if columns already exist) to support database migrations/upgrades on existing SQLite databases.
   - We must add database helper methods matching the Database Interface Contract described in `PROJECT.md`.

2. **Profile Cog Bugs**:
   - Change `get_rank` calls to `get_user_rank`.
   - Change `data.get("messages", 0)` to `data.get("total_messages", 0)`.
   - Update `profile_embed` call to `profile_embed(member, data, rank)` to match the 3-argument signature.
   - Update `leaderboard_embed` call to `leaderboard_embed(entries, ctx.guild.name)`. This renders the manual generation of `rows` (lines 102-126) in `cogs/profile.py` obsolete.

3. **Zero Emoji Enforcer**:
   - All emojis must be systematically replaced with plain text indicators (e.g. `[OK]`, `[ERROR]`, `[!]`, `[TOP]`) or removed completely in the target files.
   - This includes updating default values in database schemas (e.g., changing default title from `'Aldeano 🏠'` to `'Aldeano'`) to ensure that no emoji-containing values are stored or retrieved.

---

## Caveats

- We did not connect to the actual Discord gateway or run a live bot instance because no BOT_TOKEN or active discord API connections were configured for local testing. We assumed the bot is meant to be run via `python3 main.py`.

---

## Conclusion

Milestone 1 issues have been identified and located:
- **Database Schema**: Needs four new tables (`user_memories`, `taught_facts`, `user_inventory`, `mod_logs`), two new columns in `users` table (`coins`, `last_daily_claim`), a change in default title to `'Aldeano'` (without emoji), and the implementation of 7 new DB query methods.
- **Profile Cog**: Needs signature corrections for `profile_embed` and `leaderboard_embed`, method name corrections for `get_user_rank`, and key name corrections for `total_messages`.
- **Emoji Cleanup**: Emojis in all 8 target files must be removed or replaced.

---

## Verification Method

1. **Syntax Check**:
   Run python compiler check to ensure zero syntax or import errors:
   ```bash
   python3 -m py_compile main.py utils/database.py utils/embeds.py utils/constants.py cogs/*.py
   ```
2. **Emoji Verification**:
   Execute the following script to confirm zero emojis are left in the codebase:
   ```bash
   python3 -c "
   import os
   spanish = set('áéíóúüñÁÉÍÓÚÜÑ¡¿«»“”‘’')
   files = ['main.py', 'utils/constants.py', 'utils/embeds.py', 'cogs/admin.py', 'cogs/entertainment.py', 'cogs/personality.py', 'cogs/profile.py', 'cogs/roleplay.py']
   has_emojis = False
   for f in files:
       with open(f, 'r', encoding='utf-8') as file:
           for idx, line in enumerate(file, 1):
               for c in line:
                   o = ord(c)
                   if (0x2600 <= o <= 0x27BF or 0x1F300 <= o <= 0x1F9FF or 0x1FA00 <= o <= 0x1FAFF or o >= 0x1F000) and c not in spanish:
                       print(f'Emoji found in {f}:{idx}: {repr(c)}')
                       has_emojis = True
   if not has_emojis:
       print('Verification PASSED: 0 emojis found!')
   else:
       print('Verification FAILED: Emojis detected!')
   "
   ```
3. **Database Initialization Verification**:
   Ensure database initializes correctly and has all required columns/tables.
