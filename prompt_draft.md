# Teamwork Project Prompt — Draft

> Status: Ready for launch — awaiting user approval
> Goal: Craft prompt → get user approval → delegate to teamwork_preview

Create a highly advanced, feature-rich Discord bot called Aki with a curious learning apprentice personality. Aki must run on the custom API (endpoint: https://inference.do-ai.run/v1, key: sk-do-BwLGiu_N3ZlnEkCz1IeQXzYLtOEAJD0vL2yf0kKWN73J5Ke2NT7WoFEKAw, model: gemma-4-31B-it) and must strictly use ZERO emojis.

Working directory: /Users/aissa/Documents/bot_discord
Integrity mode: development

## Requirements

### R1. Conversation with Persistent Memory & Zero Emojis
- Aki must respond when mentioned, replied to, or with `!aki <message>`.
- Aki must strictly use ZERO emojis in all AI-generated messages.
- Maintain a database table of user facts (e.g. name, preferences, memory of past conversations). When chatting, retrieve these facts and inject them into the LLM system prompt so Aki remembers who the user is and what they like.

### R2. Teaching System
- Users can teach Aki new facts using `!enseñar <tema> <definición>`.
- Aki saves these facts in the database. When a user asks about `<tema>`, Aki can retrieve and explain the fact.

### R3. Virtual Economy System
- Daily reward system (`!diario`) giving virtual coins.
- Database table to store user balances.
- Role/title shop command (`!tienda`) where users can buy special titles or roles using coins.
- Aki narrates transactions and balances with enthusiasm.

### R4. Interactive Minigames
- `!ahorcado` (Hangman game) played interactively in Discord chat.
- `!trivia` (Trivia quiz) where Aki asks a multiple-choice question and awards coins for correct answers.
- `!duelo` (Enhanced RPG-style duel) with visual HP and action choices.

### R5. Moderation Tools
- Commands like `!kick`, `!ban`, and `!warn` with automatic logging in a moderation database table.

## Acceptance Criteria

### Conversation & Emojis
- [ ] AI responses must contain exactly 0 emojis.
- [ ] Bot retrieves long-term memory facts from the database and mentions them during conversation where appropriate.

### Economy & Games
- [ ] Users can earn coins via daily claims and trivia games.
- [ ] Minigames are fully functional without crashes.
- [ ] Bought titles are displayed on `!perfil`.
