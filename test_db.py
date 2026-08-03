import asyncio
import os
import sqlite3
from utils.database import Database

async def test():
    db_path = "data/test_aki.db"
    if os.path.exists(db_path):
        os.remove(db_path)
    
    # 1. Test first initialization (creates new tables)
    db = Database(db_path)
    await db.init_db()
    
    # Check tables in SQLite
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = [r[0] for r in cursor.fetchall()]
    print("Tables created:", tables)
    
    required_tables = ["users", "bot_mood", "command_logs", "user_facts", "economy", "user_memories", "taught_facts", "user_inventory", "mod_logs"]
    for t in required_tables:
        assert t in tables, f"Missing table {t}"
    
    # Check columns in users
    cursor.execute("PRAGMA table_info(users);")
    columns = {r[1]: r[4] for r in cursor.fetchall()}
    print("Users columns:", list(columns.keys()))
    assert "coins" in columns, "Missing coins column"
    assert "last_daily_claim" in columns, "Missing last_daily_claim column"
    assert columns["title"] == "'Aldeano'", f"Default title was {columns['title']} instead of 'Aldeano'"
    
    # 2. Test migration on existing DB
    await db.close()
    
    db = Database(db_path)
    await db.init_db()
    
    # 3. Test helper methods
    user = await db.create_user(12345, 67890)
    print("Created user:", user)
    assert user["user_id"] == 12345
    assert user["title"] == "Aldeano"
    
    bal = await db.get_balance(12345, 67890)
    print("Initial balance:", bal)
    assert bal == 0
    
    new_bal = await db.update_balance(12345, 67890, 150)
    print("Updated balance (+150):", new_bal)
    assert new_bal == 150
    assert await db.get_balance(12345, 67890) == 150
    
    new_bal = await db.update_balance(12345, 67890, -50)
    print("Updated balance (-50):", new_bal)
    assert new_bal == 100
    
    await db.save_user_memory(12345, 67890, "likes pizza")
    await db.save_user_memory(12345, 67890, "is coding")
    memories = await db.get_user_memories(12345, 67890)
    print("Memories:", memories)
    assert len(memories) == 2
    assert memories[0]["fact"] == "is coding"
    assert memories[1]["fact"] == "likes pizza"
    
    await db.save_taught_fact(67890, "hello", "hi there", 1111)
    ans = await db.get_taught_fact(67890, "hello")
    print("Taught fact trigger 'hello' ->", ans)
    assert ans == "hi there"
    
    await db.save_taught_fact(67890, "hello", "greetings", 2222)
    ans = await db.get_taught_fact(67890, "hello")
    print("Replaced taught fact trigger 'hello' ->", ans)
    assert ans == "greetings"
    
    await db.log_moderation(67890, 12345, 9999, "warn", "spamming")
    cursor.execute("SELECT * FROM mod_logs;")
    logs = cursor.fetchall()
    print("Mod logs:", logs)
    assert len(logs) == 1
    assert logs[0][4] == "warn"
    assert logs[0][5] == "spamming"
    
    await db.close()
    conn.close()
    
    if os.path.exists(db_path):
        os.remove(db_path)
        
    print("\nAll database tests passed successfully!")

if __name__ == "__main__":
    asyncio.run(test())
