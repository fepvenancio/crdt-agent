"""
Seed PostgreSQL database with sample SaaS application data.
"""

import os
import psycopg2
from datetime import datetime, timedelta
import random
from dotenv import load_dotenv

load_dotenv()


def seed_database():
    """Create tables and seed with sample data."""

    conn = psycopg2.connect(os.getenv("DATABASE_URL"))
    cur = conn.cursor()

    print("Seeding PostgreSQL database...")
    print("=" * 50)

    # 1. Create tables
    print("\n[1/4] Creating tables...")

    cur.execute("""
        DROP TABLE IF EXISTS events CASCADE;
        DROP TABLE IF EXISTS subscriptions CASCADE;
        DROP TABLE IF EXISTS users CASCADE;
        DROP TABLE IF EXISTS products CASCADE;
    """)

    cur.execute("""
        CREATE TABLE users (
            id SERIAL PRIMARY KEY,
            email VARCHAR(255) UNIQUE NOT NULL,
            name VARCHAR(255),
            plan VARCHAR(50) DEFAULT 'free',
            status VARCHAR(50) DEFAULT 'active',
            created_at TIMESTAMP DEFAULT NOW(),
            last_login_at TIMESTAMP
        )
    """)
    print("  Created: users")

    cur.execute("""
        CREATE TABLE products (
            id SERIAL PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            price DECIMAL(10,2) NOT NULL,
            category VARCHAR(100),
            active BOOLEAN DEFAULT true,
            created_at TIMESTAMP DEFAULT NOW()
        )
    """)
    print("  Created: products")

    cur.execute("""
        CREATE TABLE subscriptions (
            id SERIAL PRIMARY KEY,
            user_id INTEGER REFERENCES users(id),
            plan VARCHAR(50) NOT NULL,
            status VARCHAR(50) DEFAULT 'active',
            mrr DECIMAL(10,2),
            started_at TIMESTAMP DEFAULT NOW(),
            canceled_at TIMESTAMP,
            created_at TIMESTAMP DEFAULT NOW()
        )
    """)
    print("  Created: subscriptions")

    cur.execute("""
        CREATE TABLE events (
            id SERIAL PRIMARY KEY,
            user_id INTEGER REFERENCES users(id),
            event_type VARCHAR(100) NOT NULL,
            metadata JSONB,
            created_at TIMESTAMP DEFAULT NOW()
        )
    """)
    print("  Created: events")

    # 2. Seed users
    print("\n[2/4] Seeding users...")
    plans = ['free', 'starter', 'pro', 'enterprise']
    statuses = ['active', 'active', 'active', 'inactive', 'churned']

    users = []
    for i in range(50):
        email = f"user{i+1}@example.com"
        name = f"User {i+1}"
        plan = random.choice(plans)
        status = random.choice(statuses)
        created_at = datetime.now() - timedelta(days=random.randint(1, 180))
        last_login = created_at + timedelta(days=random.randint(0, 30)) if status == 'active' else None

        cur.execute("""
            INSERT INTO users (email, name, plan, status, created_at, last_login_at)
            VALUES (%s, %s, %s, %s, %s, %s) RETURNING id
        """, (email, name, plan, status, created_at, last_login))
        users.append(cur.fetchone()[0])

    print(f"  Created {len(users)} users")

    # 3. Seed products
    print("\n[3/4] Seeding products...")
    products_data = [
        ("Starter Plan", 9.99, "subscription"),
        ("Pro Plan", 29.99, "subscription"),
        ("Enterprise Plan", 99.99, "subscription"),
        ("API Addon", 19.99, "addon"),
        ("Premium Support", 49.99, "addon"),
    ]

    for name, price, category in products_data:
        cur.execute("""
            INSERT INTO products (name, price, category)
            VALUES (%s, %s, %s)
        """, (name, price, category))

    print(f"  Created {len(products_data)} products")

    # 4. Seed subscriptions
    print("\n[4/4] Seeding subscriptions and events...")
    mrr_values = {'starter': 9.99, 'pro': 29.99, 'enterprise': 99.99}

    sub_count = 0
    event_count = 0

    for user_id in users:
        # Get user's plan
        cur.execute("SELECT plan, created_at FROM users WHERE id = %s", (user_id,))
        user = cur.fetchone()
        plan, user_created = user

        if plan != 'free':
            # Create subscription
            status = random.choice(['active', 'active', 'active', 'canceled'])
            started_at = user_created + timedelta(days=random.randint(0, 7))
            canceled_at = started_at + timedelta(days=random.randint(30, 90)) if status == 'canceled' else None

            cur.execute("""
                INSERT INTO subscriptions (user_id, plan, status, mrr, started_at, canceled_at, created_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (user_id, plan, status, mrr_values.get(plan, 0), started_at, canceled_at, started_at))
            sub_count += 1

        # Create some events
        event_types = ['page_view', 'feature_used', 'api_call', 'login', 'export']
        num_events = random.randint(5, 20)

        for _ in range(num_events):
            event_type = random.choice(event_types)
            event_time = user_created + timedelta(
                days=random.randint(0, 30),
                hours=random.randint(0, 23),
                minutes=random.randint(0, 59)
            )

            cur.execute("""
                INSERT INTO events (user_id, event_type, created_at)
                VALUES (%s, %s, %s)
            """, (user_id, event_type, event_time))
            event_count += 1

    print(f"  Created {sub_count} subscriptions")
    print(f"  Created {event_count} events")

    conn.commit()
    cur.close()
    conn.close()

    print("\n" + "=" * 50)
    print("Done! Database seeded successfully.")
    print("\nSummary:")
    print(f"  - 4 tables created")
    print(f"  - {len(users)} users")
    print(f"  - {len(products_data)} products")
    print(f"  - {sub_count} subscriptions")
    print(f"  - {event_count} events")
    print("\nRun 'python -m examples.postgres_demo' to analyze this data.")


if __name__ == "__main__":
    seed_database()
