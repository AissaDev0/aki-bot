# Original User Request

## Initial Request — 2026-07-02T01:22:56+02:00

Objective: Orchestrate and implement all bot milestones defined in /Users/aissa/Documents/bot_discord/PROJECT.md to refactor/build the Aki bot (R1-R5) and ensure zero emojis are used.

Guidelines:
1. Read the initial codebase analysis report at /Users/aissa/Documents/bot_discord/.agents/explorer_initial/handoff.md.
2. Execute the implementation track for:
   - Milestone 1: DB Refactoring (adding user_memories, taught_facts, user_inventory, mod_logs tables, and coins / last_daily_claim to users table) & Core Emojis Cleanup (remove all emojis from main.py, utils/constants.py, utils/embeds.py, cogs and fix profile.py bugs).
   - Milestone 2: AI conversation (R1) with memory retrieval and system prompt facts injection, plus automatic facts extraction.
   - Milestone 3: Teaching System (R2) command !enseñar and response trigger integration.
   - Milestone 4: Economy (R3) with !diario, balance checks, and !tienda role/title shop (displaying purchased titles in !perfil).
   - Milestone 5: Minigames (R4) including hangman (!ahorcado), trivia with button UIs (!trivia), and turn-based RPG duel with buttons (!duelo).
   - Milestone 6: Moderation (R5) command suite (!kick, !ban, !warn) with permissions verification and mod logging database updates.
3. Ensure no emojis are used in any generated response.
4. Wait for /Users/aissa/Documents/bot_discord/TEST_READY.md to be published by the E2E Testing track. Then run the Final Milestone:
   - Phase 1: Pass 100% of the E2E test suite (Tiers 1-4).
   - Phase 2: Adversarial Coverage Hardening (Tier 5) using Challenger.
5. Delegate execution to workers, verify build/test results, and send completion report to parent (d905e74a-c0f9-4fef-aee4-0bb7d2d0530e). Use working directory /Users/aissa/Documents/bot_discord/.agents/implementation/.
