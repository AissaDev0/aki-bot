# Original User Request

## 2026-07-02T02:22:12+02:00

You are a worker subagent.
Your task is to write the file `/Users/aissa/Documents/bot_discord/TEST_INFRA.md` with the following content:

# E2E Test Infra: Aki Discord Bot

## Test Philosophy
- Opaque-box, requirement-driven. No dependency on implementation design.
- Methodology: Category-Partition + Boundary Value Analysis (BVA) + Pairwise Combinatorial Testing + Real-World Workload Testing.
- Strict Emoji Validation: Every response (text or embed) sent by the bot must contain exactly 0 emojis.

## Feature Inventory
| # | Feature | Source (requirement) | Tier 1 (Coverage) | Tier 2 (Boundary/Corner) | Tier 3 (Cross-Feature) |
|---|---------|---------------------|:------:|:------:|:------:|
| 1 | R1: Conversation & Memory | ORIGINAL_REQUEST §R1 | 5 | 5 | Yes |
| 2 | R2: Teaching System | ORIGINAL_REQUEST §R2 | 5 | 5 | Yes |
| 3 | R3: Economy & Shop | ORIGINAL_REQUEST §R3 | 5 | 5 | Yes |
| 4 | R4: Minigames (Ahorcado/Trivia/Duelo) | ORIGINAL_REQUEST §R4 | 5 | 5 | Yes |
| 5 | R5: Moderation (Warn/Kick/Ban) | ORIGINAL_REQUEST §R5 | 5 | 5 | Yes |

## Test Architecture
- **Test Runner**: Python `unittest` framework.
- **Invocation**: `python3 -m unittest discover -s tests -p "test_*.py"`
- **Pass/Fail Semantics**: Standard exit codes (0 for success, non-zero for failures/errors).
- **Test Harness**: Simulated discord.py structures (`MockBot`, `MockContext`, `MockMessage`, `MockGuild`, `MockMember`). Bypasses active gateway connections and custom inference API (mocked offline responses).
- **Directory Layout**:
  - `tests/test_harness.py`: Custom mock environment and structures.
  - `tests/test_e2e.py`: Main test suite implementing Tiers 1-4.

## Real-World Application Scenarios (Tier 4)
| # | Scenario | Features Exercised | Complexity |
|---|----------|--------------------|------------|
| 1 | Continuous Conversation with Memory | R1, R2 | Medium |
| 2 | Minigames to Economy to Shop | R3, R4 | High |
| 3 | Admin Moderation and Economy Logging | R3, R5 | Medium |
| 4 | High-load Interactive Dueling | R3, R4 | High |
| 5 | Full User Lifecycle (Daily, Shop, Duel, Profile) | R1, R3, R4 | High |

## Coverage Thresholds
- Tier 1: >=5 per feature (Total >=25 tests)
- Tier 2: >=5 per feature (Total >=25 tests)
- Tier 3: pairwise coverage of major feature interactions (Total >=5 tests)
- Tier 4: >=5 realistic application scenarios (Total >=5 tests)
- Emoji Validation: 100% of bot messages validated.

MANDATORY INTEGRITY WARNING:
> DO NOT CHEAT. All implementations must be genuine. DO NOT
> hardcode test results, create dummy/facade implementations, or
> circumvent the intended task. A Forensic Auditor will independently
> verify your work. Integrity violations WILL be detected and your
> work WILL be rejected.

Use the `write_to_file` tool to write the content exactly as requested to `/Users/aissa/Documents/bot_discord/TEST_INFRA.md`.
Once written, verify the file contents and write a short handoff report. Send a message back to the parent indicating completion.

Your working directory is `/Users/aissa/Documents/bot_discord/.agents/worker_test_infra_runner`.
Initialize a briefing.md and progress.md in your working directory, and update them as you execute.
