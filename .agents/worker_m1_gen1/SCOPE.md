# Scope: Milestone 1 of Aki Discord Bot

## Architecture
- Aki Discord Bot is a discord.py bot with sqlite3 database.
- Cogs contain the bot command/listener classes.
- Utils contains database.py, constants.py, embeds.py.

## Milestones
| # | Name | Scope | Dependencies | Status |
|---|------|-------|-------------|--------|
| 1 | DB Refactoring | Modify database.py to add tables, columns, migrations, methods, and clean title | None | PLANNED |
| 2 | Emojis Cleanup | Remove all emojis from main.py, utils/constants.py, utils/embeds.py, and cogs/ | M1 | PLANNED |
| 3 | Fix Profile Cog | Fix cogs/profile.py database calls, fields, and embed signature mismatches | M1 | PLANNED |
| 4 | Verification | Run compilation checks, database tests, startup checks, and write handoff | M1, M2, M3 | PLANNED |

## Interface Contracts
### database.py helper methods
- `get_user_memories(self, user_id: int, guild_id: int) -> list[dict]`
- `save_user_memory(self, user_id: int, guild_id: int, fact: str) -> None`
- `get_taught_fact(self, guild_id: int, trigger_name: str) -> str | None`
- `save_taught_fact(self, guild_id: int, trigger_name: str, response_content: str, created_by: int) -> None`
- `get_balance(self, user_id: int, guild_id: int) -> int`
- `update_balance(self, user_id: int, guild_id: int, amount: int) -> int`
- `log_moderation(self, guild_id: int, user_id: int, moderator_id: int, action: str, reason: str) -> None`
