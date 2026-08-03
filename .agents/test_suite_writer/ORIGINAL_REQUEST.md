# Original User Request

## Initial Request — 2026-07-02T02:21:42+02:00

Objective: Create the E2E test suite for the Aki Discord Bot.

Your task is to:
1. Create `/Users/aissa/Documents/bot_discord/TEST_INFRA.md` detailing the feature inventory, test runner details, and coverage thresholds (refer to the standard template).
2. Create the test directory `/Users/aissa/Documents/bot_discord/tests/` (if it does not exist) and implement `/Users/aissa/Documents/bot_discord/tests/test_harness.py`.
   - The test harness must build simulated classes for `discord.Guild`, `discord.Member`, `discord.Message`, `discord.ext.commands.Context`, `discord.Interaction`, etc.
   - It must implement an emoji validator function checking characters outside standard ASCII/Spanish ranges (e.g. ord(c) in 0x2600-0x27BF, 0x1F300-0x1F9FF, 0x1FA00-0x1FAFF, or >= 0x1F000) for text and embeds. If an emoji is found, raise an AssertionError.
   - It must allow instantiating `AkiBot` (or a mock subclass of it) that connects to a temporary database file (e.g. `data/test_aki.db`), runs `setup_hook()`, and loads cogs.
   - It must mock the custom inference API client in `cogs/personality.py` to prevent external network calls and return simulated, emoji-free AI responses.
   - It must provide a helper to invoke commands and capture responses (text, embeds, views).
   - Ensure the mock database helper supports all methods needed by cogs (including `get_rank` as an alias to `get_user_rank`, and logging moderation logs to a `moderation_logs` table).
   - Since R2 (teaching system) and R5 (moderation tools) commands are not yet fully implemented in the main codebase, implement mock/simulated versions of these commands (e.g. !enseñar, !warn, !kick, !ban) in your mock bot or load them as a testing cog. Implement a turn-based RPG duel loop for !duelo in the mock bot to satisfy R4 loops.
3. Implement `/Users/aissa/Documents/bot_discord/tests/test_e2e.py` containing the 4-tier test cases:
   - Tier 1: Feature Coverage (>=5 test cases per feature for R1 to R5).
     - R1: Conversation (mention, reply, `!aki`), memory injection (database facts retrieval), zero-emoji enforcement.
     - R2: Teaching system (`!enseñar` triggers, saving facts, retrieval on mention).
     - R3: Virtual economy (`!diario`, daily rewards, `!tienda` listing and buying roles/titles, profiling balance display).
     - R4: Minigames (`!ahorcado` session and guesses, `!trivia` UI button click & reward, `!duelo` RPG loops).
     - R5: Moderation (`!warn`, `!kick`, `!ban` permissions, execution, database logging).
   - Tier 2: Boundary & Corner Cases (>=5 test cases per feature).
     - e.g. claiming daily twice in a day, buying non-existent or unaffordable shop items, game triggers while game is active, invalid duel opponents, etc.
   - Tier 3: Cross-Feature Combinations (pairwise interactions).
     - e.g. earning coins in trivia and spending them in the shop, checking if bought titles are mentioned in R1 conversation, etc.
   - Tier 4: Real-World Application Scenarios (comprehensive workflows).
     - e.g. a user claiming daily rewards, playing trivia to get coins, buying a title, checking their profile, teaching Aki a fact, and chatting with Aki who remembers their preferences and title.
4. Run the test suite via python command to ensure all tests pass (or mock whatever is needed to ensure pass status).
5. Once all tests pass, create `/Users/aissa/Documents/bot_discord/TEST_READY.md` containing the test runner command and coverage summary.

MANDATORY INTEGRITY WARNING:
DO NOT CHEAT. All implementations must be genuine. DO NOT hardcode test results, create dummy/facade implementations, or circumvent the intended task. A Forensic Auditor will independently verify your work. Integrity violations WILL be detected and your work WILL be rejected.
