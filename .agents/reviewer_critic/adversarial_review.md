## Challenge Summary

**Overall risk assessment**: HIGH

## Challenges

### [High] Challenge 1: Lack of Mock Test Harness Design Details
- **Assumption challenged**: The assumption that a standard, opaque-box, mock-based E2E test harness can easily simulate Discord interactions and SQLite queries without a concrete design in place.
- **Attack scenario**: If the database is actively writing to `data/ruki.db` during tests, test runs will interfere with production/development database state. Moreover, without mocking `discord.py` API calls (like guild, member, message creation, and channel events), the E2E tests will fail due to lack of connection to Discord gateway.
- **Blast radius**: 100% test failure rate or incorrect assertions when testing offline.
- **Mitigation**: Detailed mock wrappers must be designed for `discord.py` objects, and the database path `DB_PATH` in `config.py` must be dynamic (e.g. using a test DB file or in-memory SQLite) to isolate test data from production.

### [Medium] Challenge 2: Zero Emoji Constraint Enforcement Strategy
- **Assumption challenged**: The assumption that static code scanning (like `scan_emojis.py`) or simple prompts will be sufficient to guarantee a 100% emoji-free output from the AI personality.
- **Attack scenario**: The AI model `gemma-4-31B-it` could generate emojis due to user prompts explicitly asking it to do so (e.g. "Aki, use a smiley face emoji"), bypassing system prompt instructions.
- **Blast radius**: Violation of the critical Zero Emojis requirement in conversations.
- **Mitigation**: Implement a runtime output interceptor or filter in `cogs/personality.py` that post-processes all bot messages, stripping or replacing any emoji unicode sequences before they are sent to Discord.

## Stress Test Results

- Test Execution → No test execution was performed because no tests exist.

## Unchallenged Areas

- Bot runtime behaviors and command logic — reason not challenged: The bot implementation (Milestone 1) is currently in-progress and contains known syntax/runtime errors (such as `get_rank` vs `get_user_rank` mismatch) and hardcoded emojis that have not yet been cleaned.
