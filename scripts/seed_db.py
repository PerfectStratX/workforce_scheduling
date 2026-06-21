"""Seed script — generates a sample security company for testing."""
import asyncio
import random
from sqlalchemy import text
from db.client import async_session

# Sample security company: 50 guards, 7 days, 3 shifts
FIRST_NAMES = ["Marcus", "Elena", "Jamal", "Sofia", "Wei", "Olga", "Raj", "Maria", "David", "Aisha"]
LAST_NAMES = ["Reed", "Volkov", "Okafor", "Garcia", "Chen", "Petrova", "Patel", "Silva", "Kim", "Hassan"]


async def seed():
    async with async_session() as session:
        # Create employees table (Day 1 — migrations come Day 2)
        await session.execute(text("""
            CREATE TABLE IF NOT EXISTS employees (
                id SERIAL PRIMARY KEY,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                role TEXT DEFAULT 'guard',
                hire_date DATE DEFAULT CURRENT_DATE,
                active BOOLEAN DEFAULT true
            );
        """))

        await session.execute(text("""
            CREATE TABLE IF NOT EXISTS shifts (
                id SERIAL PRIMARY KEY,
                employee_id INTEGER REFERENCES employees(id),
                day INTEGER NOT NULL,
                shift_type INTEGER NOT NULL,
                start_time TIME,
                end_time TIME,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """))

        # Seed 50 employees
        for i in range(50):
            fn = random.choice(FIRST_NAMES)
            ln = random.choice(LAST_NAMES)
            await session.execute(
                text("INSERT INTO employees (first_name, last_name) VALUES (:fn, :ln)"),
                {"fn": fn, "ln": ln},
            )

        await session.commit()
        count = await session.execute(text("SELECT COUNT(*) FROM employees"))
        print(f"Seeded {count.scalar()} employees")


if __name__ == "__main__":
    asyncio.run(seed())
