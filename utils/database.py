"""
Gestor de base de datos asíncrono para Ruki.
Usa aiosqlite para operaciones no-bloqueantes.
"""

import time
import aiosqlite

from config import DB_PATH
from utils.constants import get_title, xp_for_level


class Database:
    """Administra todas las operaciones de base de datos de Ruki."""

    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self.db: aiosqlite.Connection | None = None

    # ── Inicialización ───────────────────────────────────────────────

    async def init_db(self) -> None:
        """Crea la conexión y las tablas si no existen."""
        import os
        os.makedirs(os.path.dirname(self.db_path) or ".", exist_ok=True)

        self.db = await aiosqlite.connect(self.db_path)
        self.db.row_factory = aiosqlite.Row

        await self.db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER,
                guild_id INTEGER,
                xp INTEGER DEFAULT 0,
                level INTEGER DEFAULT 1,
                total_messages INTEGER DEFAULT 0,
                last_xp_time REAL DEFAULT 0,
                streak_days INTEGER DEFAULT 0,
                last_active TEXT,
                title TEXT DEFAULT 'Aldeano',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                coins INTEGER DEFAULT 0,
                last_daily_claim TEXT,
                PRIMARY KEY (user_id, guild_id)
            )
        """)

        # Migration for existing users table
        async with self.db.execute("PRAGMA table_info(users)") as cursor:
            columns = [row[1] for row in await cursor.fetchall()]
        if "coins" not in columns:
            await self.db.execute("ALTER TABLE users ADD COLUMN coins INTEGER DEFAULT 0")
        if "last_daily_claim" not in columns:
            await self.db.execute("ALTER TABLE users ADD COLUMN last_daily_claim TEXT")

        await self.db.execute("""
            CREATE TABLE IF NOT EXISTS bot_mood (
                guild_id INTEGER PRIMARY KEY,
                mood TEXT DEFAULT 'neutral',
                mood_points INTEGER DEFAULT 50,
                last_updated TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        await self.db.execute("""
            CREATE TABLE IF NOT EXISTS command_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                guild_id INTEGER,
                command TEXT,
                timestamp TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        await self.db.execute("""
            CREATE TABLE IF NOT EXISTS user_facts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                guild_id INTEGER NOT NULL,
                fact TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        await self.db.execute("""
            CREATE TABLE IF NOT EXISTS economy (
                user_id INTEGER,
                guild_id INTEGER,
                coins INTEGER DEFAULT 0,
                last_daily TEXT,
                streak INTEGER DEFAULT 0,
                PRIMARY KEY (user_id, guild_id)
            )
        """)

        await self.db.execute("""
            CREATE TABLE IF NOT EXISTS user_memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                guild_id INTEGER,
                fact TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        await self.db.execute("""
            CREATE TABLE IF NOT EXISTS taught_facts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                guild_id INTEGER,
                trigger_name TEXT,
                response_content TEXT,
                created_by INTEGER,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        await self.db.execute("""
            CREATE TABLE IF NOT EXISTS user_inventory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                guild_id INTEGER,
                item_type TEXT,
                item_value TEXT,
                purchased_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        await self.db.execute("""
            CREATE TABLE IF NOT EXISTS mod_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                guild_id INTEGER,
                user_id INTEGER,
                moderator_id INTEGER,
                action TEXT,
                reason TEXT,
                timestamp TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        await self.db.commit()

    # ── Usuarios ─────────────────────────────────────────────────────

    async def get_user(self, user_id: int, guild_id: int) -> dict | None:
        """Obtiene los datos de un usuario o None si no existe."""
        async with self.db.execute(
            "SELECT * FROM users WHERE user_id = ? AND guild_id = ?",
            (user_id, guild_id),
        ) as cursor:
            row = await cursor.fetchone()
            if row is None:
                return None
            return dict(row)

    async def create_user(self, user_id: int, guild_id: int) -> dict:
        """Crea un nuevo usuario y devuelve sus datos."""
        await self.db.execute(
            """INSERT OR IGNORE INTO users (user_id, guild_id, last_active)
               VALUES (?, ?, datetime('now'))""",
            (user_id, guild_id),
        )
        await self.db.commit()
        return await self.get_user(user_id, guild_id)

    # ── XP y Niveles ─────────────────────────────────────────────────

    async def update_xp(
        self, user_id: int, guild_id: int, xp_amount: int
    ) -> tuple[int, int, bool]:
        """
        Añade XP a un usuario.
        Retorna (new_xp, new_level, leveled_up).
        También actualiza total_messages, last_active y last_xp_time.
        """
        user = await self.get_user(user_id, guild_id)
        if user is None:
            user = await self.create_user(user_id, guild_id)

        new_xp = user["xp"] + xp_amount
        old_level = user["level"]
        new_level = old_level

        # Calcular si subió de nivel
        while new_xp >= xp_for_level(new_level + 1):
            new_level += 1

        leveled_up = new_level > old_level
        new_title = get_title(new_level)

        await self.db.execute(
            """UPDATE users
               SET xp = ?,
                   level = ?,
                   total_messages = total_messages + 1,
                   last_xp_time = ?,
                   last_active = datetime('now'),
                   title = ?
               WHERE user_id = ? AND guild_id = ?""",
            (new_xp, new_level, time.time(), new_title, user_id, guild_id),
        )
        await self.db.commit()

        return new_xp, new_level, leveled_up

    # ── Leaderboard ──────────────────────────────────────────────────

    async def get_leaderboard(
        self, guild_id: int, limit: int = 10
    ) -> list[dict]:
        """Devuelve el top de usuarios por XP."""
        async with self.db.execute(
            """SELECT user_id, xp, level, title, total_messages
               FROM users
               WHERE guild_id = ?
               ORDER BY xp DESC
               LIMIT ?""",
            (guild_id, limit),
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]

    async def get_user_rank(self, user_id: int, guild_id: int) -> int:
        """Devuelve la posición del usuario en el leaderboard (1-indexed)."""
        async with self.db.execute(
            """SELECT COUNT(*) + 1 AS rank
               FROM users
               WHERE guild_id = ? AND xp > (
                   SELECT COALESCE(xp, 0)
                   FROM users
                   WHERE user_id = ? AND guild_id = ?
               )""",
            (guild_id, user_id, guild_id),
        ) as cursor:
            row = await cursor.fetchone()
            return row["rank"] if row else 0

    # ── Estado de ánimo ──────────────────────────────────────────────

    async def get_mood(self, guild_id: int) -> dict | None:
        """Obtiene el mood actual de Ruki en un servidor."""
        async with self.db.execute(
            "SELECT * FROM bot_mood WHERE guild_id = ?",
            (guild_id,),
        ) as cursor:
            row = await cursor.fetchone()
            if row is None:
                # Crear mood por defecto
                await self.db.execute(
                    """INSERT OR IGNORE INTO bot_mood (guild_id)
                       VALUES (?)""",
                    (guild_id,),
                )
                await self.db.commit()
                return {"guild_id": guild_id, "mood": "neutral", "mood_points": 50}
            return dict(row)

    async def update_mood(
        self, guild_id: int, mood: str, points: int
    ) -> None:
        """Actualiza el estado de ánimo de Ruki."""
        await self.db.execute(
            """INSERT INTO bot_mood (guild_id, mood, mood_points, last_updated)
               VALUES (?, ?, ?, datetime('now'))
               ON CONFLICT(guild_id) DO UPDATE SET
                   mood = excluded.mood,
                   mood_points = excluded.mood_points,
                   last_updated = excluded.last_updated""",
            (guild_id, mood, points),
        )
        await self.db.commit()

    async def add_mood_points(self, guild_id: int, points: int) -> None:
        """Suma puntos al mood actual de un servidor."""
        mood_data = await self.get_mood(guild_id)
        current = mood_data.get("mood_points", 50)
        new_points = min(100, max(0, current + points))
        # Determinar mood basado en puntos
        if new_points >= 80:
            mood = "feliz"
        elif new_points >= 60:
            mood = "hiperactiva"
        elif new_points >= 40:
            mood = "neutral"
        elif new_points >= 20:
            mood = "melancolica"
        else:
            mood = "irritada"
        await self.update_mood(guild_id, mood, new_points)

    async def set_mood(self, guild_id: int, mood: str) -> None:
        """Establece el mood directamente (por nombre)."""
        mood_data = await self.get_mood(guild_id)
        points = mood_data.get("mood_points", 50)
        await self.update_mood(guild_id, mood, points)

    async def set_mood_points(self, guild_id: int, points: int) -> None:
        """Establece los puntos de mood directamente."""
        mood_data = await self.get_mood(guild_id)
        mood = mood_data.get("mood", "neutral")
        await self.update_mood(guild_id, mood, min(100, max(0, points)))

    async def update_title(
        self, user_id: int, guild_id: int, title: str
    ) -> None:
        """Actualiza el título de un usuario."""
        await self.db.execute(
            "UPDATE users SET title = ? WHERE user_id = ? AND guild_id = ?",
            (title, user_id, guild_id),
        )
        await self.db.commit()

    async def add_xp(
        self, user_id: int, guild_id: int, xp_amount: int
    ) -> None:
        """Añade XP sin chequear level-up (para bonuses de duelo etc.)."""
        user = await self.get_user(user_id, guild_id)
        if user is None:
            await self.create_user(user_id, guild_id)
        await self.db.execute(
            "UPDATE users SET xp = xp + ? WHERE user_id = ? AND guild_id = ?",
            (xp_amount, user_id, guild_id),
        )
        await self.db.commit()

    # ── Logging ──────────────────────────────────────────────────────

    async def log_command(
        self, user_id: int, guild_id: int, command: str
    ) -> None:
        """Registra el uso de un comando."""
        await self.db.execute(
            """INSERT INTO command_logs (user_id, guild_id, command)
               VALUES (?, ?, ?)""",
            (user_id, guild_id, command),
        )
        await self.db.commit()

    # ── Estadísticas ─────────────────────────────────────────────────

    async def get_stats(self, guild_id: int) -> dict:
        """Obtiene estadísticas globales del servidor."""
        stats = {}

        async with self.db.execute(
            "SELECT COUNT(*) AS total FROM users WHERE guild_id = ?",
            (guild_id,),
        ) as cursor:
            row = await cursor.fetchone()
            stats["total_users"] = row["total"] if row else 0

        async with self.db.execute(
            "SELECT COUNT(*) AS total FROM command_logs WHERE guild_id = ?",
            (guild_id,),
        ) as cursor:
            row = await cursor.fetchone()
            stats["total_commands"] = row["total"] if row else 0

        async with self.db.execute(
            "SELECT SUM(total_messages) AS total FROM users WHERE guild_id = ?",
            (guild_id,),
        ) as cursor:
            row = await cursor.fetchone()
            stats["total_messages"] = row["total"] if row else 0

        async with self.db.execute(
            """SELECT AVG(level) AS avg_level
               FROM users WHERE guild_id = ?""",
            (guild_id,),
        ) as cursor:
            row = await cursor.fetchone()
            stats["avg_level"] = round(row["avg_level"] or 0, 1)

        return stats

    # ── Memoria de usuario ───────────────────────────────────────────

    async def add_user_fact(self, user_id: int, guild_id: int, fact: str) -> None:
        """Guarda un hecho aprendido sobre un usuario."""
        await self.db.execute(
            "INSERT INTO user_facts (user_id, guild_id, fact) VALUES (?, ?, ?)",
            (user_id, guild_id, fact),
        )
        await self.db.commit()

    async def get_user_facts(self, user_id: int, guild_id: int, limit: int = 10) -> list[str]:
        """Obtiene los últimos hechos conocidos sobre un usuario."""
        async with self.db.execute(
            """SELECT fact FROM user_facts
               WHERE user_id = ? AND guild_id = ?
               ORDER BY created_at DESC LIMIT ?""",
            (user_id, guild_id, limit),
        ) as cursor:
            rows = await cursor.fetchall()
            return [row["fact"] for row in rows]

    async def clear_user_facts(self, user_id: int, guild_id: int) -> None:
        """Borra todos los hechos de un usuario."""
        await self.db.execute(
            "DELETE FROM user_facts WHERE user_id = ? AND guild_id = ?",
            (user_id, guild_id),
        )
        await self.db.commit()

    # ── Economía ─────────────────────────────────────────────────────

    async def get_economy(self, user_id: int, guild_id: int) -> dict:
        """Obtiene el balance de un usuario, creándolo si no existe."""
        async with self.db.execute(
            "SELECT * FROM economy WHERE user_id = ? AND guild_id = ?",
            (user_id, guild_id),
        ) as cursor:
            row = await cursor.fetchone()
        if row is None:
            await self.db.execute(
                "INSERT OR IGNORE INTO economy (user_id, guild_id) VALUES (?, ?)",
                (user_id, guild_id),
            )
            await self.db.commit()
            return {"user_id": user_id, "guild_id": guild_id, "coins": 0, "last_daily": None, "streak": 0}
        return dict(row)

    async def add_coins(self, user_id: int, guild_id: int, amount: int) -> int:
        """Añade monedas a un usuario. Devuelve el nuevo saldo."""
        await self.get_economy(user_id, guild_id)  # Ensure exists
        await self.db.execute(
            "UPDATE economy SET coins = coins + ? WHERE user_id = ? AND guild_id = ?",
            (max(0, amount), user_id, guild_id),
        )
        await self.db.commit()
        eco = await self.get_economy(user_id, guild_id)
        return eco["coins"]

    async def remove_coins(self, user_id: int, guild_id: int, amount: int) -> tuple[bool, int]:
        """Elimina monedas si hay suficiente saldo. Devuelve (success, new_balance)."""
        eco = await self.get_economy(user_id, guild_id)
        if eco["coins"] < amount:
            return False, eco["coins"]
        await self.db.execute(
            "UPDATE economy SET coins = coins - ? WHERE user_id = ? AND guild_id = ?",
            (amount, user_id, guild_id),
        )
        await self.db.commit()
        return True, eco["coins"] - amount

    async def claim_daily(self, user_id: int, guild_id: int) -> tuple[bool, int, int, int]:
        """Reclama recompensa diaria. Devuelve (success, coins_earned, streak, new_balance)."""
        from datetime import date
        eco = await self.get_economy(user_id, guild_id)
        today = str(date.today())
        last = eco.get("last_daily")

        if last == today:
            return False, 0, eco.get("streak", 0), eco["coins"]

        from datetime import timedelta
        yesterday = str(date.today() - timedelta(days=1))
        streak = (eco.get("streak", 0) + 1) if last == yesterday else 1
        base = 100
        bonus = min(streak * 10, 100)  # Up to +100 bonus for streak
        coins_earned = base + bonus

        await self.db.execute(
            """UPDATE economy
               SET coins = coins + ?, last_daily = ?, streak = ?
               WHERE user_id = ? AND guild_id = ?""",
            (coins_earned, today, streak, user_id, guild_id),
        )
        await self.db.commit()
        eco = await self.get_economy(user_id, guild_id)
        return True, coins_earned, streak, eco["coins"]

    async def get_economy_leaderboard(self, guild_id: int, limit: int = 10) -> list[dict]:
        """Leaderboard de monedas."""
        async with self.db.execute(
            """SELECT user_id, coins, streak FROM economy
               WHERE guild_id = ?
               ORDER BY coins DESC LIMIT ?""",
            (guild_id, limit),
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]

    async def get_user_memories(self, user_id: int, guild_id: int) -> list[dict]:
        """Obtiene los recuerdos guardados de un usuario."""
        async with self.db.execute(
            "SELECT * FROM user_memories WHERE user_id = ? AND guild_id = ? ORDER BY created_at DESC",
            (user_id, guild_id),
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]

    async def save_user_memory(self, user_id: int, guild_id: int, fact: str) -> None:
        """Guarda un recuerdo de un usuario."""
        await self.db.execute(
            "INSERT INTO user_memories (user_id, guild_id, fact) VALUES (?, ?, ?)",
            (user_id, guild_id, fact),
        )
        await self.db.commit()

    async def get_taught_fact(self, guild_id: int, trigger_name: str) -> str | None:
        """Obtiene el contenido de respuesta para un trigger enseñado."""
        async with self.db.execute(
            "SELECT response_content FROM taught_facts WHERE guild_id = ? AND trigger_name = ?",
            (guild_id, trigger_name),
        ) as cursor:
            row = await cursor.fetchone()
            return row["response_content"] if row else None

    async def save_taught_fact(self, guild_id: int, trigger_name: str, response_content: str, created_by: int) -> None:
        """Guarda o reemplaza un hecho enseñado."""
        async with self.db.execute(
            "SELECT id FROM taught_facts WHERE guild_id = ? AND trigger_name = ?",
            (guild_id, trigger_name),
        ) as cursor:
            row = await cursor.fetchone()
        
        if row:
            await self.db.execute(
                "UPDATE taught_facts SET response_content = ?, created_by = ?, created_at = CURRENT_TIMESTAMP WHERE id = ?",
                (response_content, created_by, row["id"]),
            )
        else:
            await self.db.execute(
                "INSERT INTO taught_facts (guild_id, trigger_name, response_content, created_by) VALUES (?, ?, ?, ?)",
                (guild_id, trigger_name, response_content, created_by),
            )
        await self.db.commit()

    async def get_balance(self, user_id: int, guild_id: int) -> int:
        """Obtiene el saldo de monedas de un usuario, asegurando que exista."""
        user = await self.get_user(user_id, guild_id)
        if user is None:
            user = await self.create_user(user_id, guild_id)
        return user.get("coins", 0)

    async def update_balance(self, user_id: int, guild_id: int, amount: int) -> int:
        """Añade o resta monedas al saldo de un usuario, asegurando que exista. Retorna el nuevo saldo."""
        user = await self.get_user(user_id, guild_id)
        if user is None:
            user = await self.create_user(user_id, guild_id)
        
        new_balance = user.get("coins", 0) + amount
        await self.db.execute(
            "UPDATE users SET coins = ? WHERE user_id = ? AND guild_id = ?",
            (new_balance, user_id, guild_id),
        )
        await self.db.commit()
        return new_balance

    async def log_moderation(self, guild_id: int, user_id: int, moderator_id: int, action: str, reason: str) -> None:
        """Registra una acción de moderación."""
        await self.db.execute(
            "INSERT INTO mod_logs (guild_id, user_id, moderator_id, action, reason) VALUES (?, ?, ?, ?, ?)",
            (guild_id, user_id, moderator_id, action, reason),
        )
        await self.db.commit()

    # ── Cierre ───────────────────────────────────────────────────────

    async def close(self) -> None:
        """Cierra la conexión a la base de datos."""
        if self.db:
            await self.db.close()
            self.db = None
