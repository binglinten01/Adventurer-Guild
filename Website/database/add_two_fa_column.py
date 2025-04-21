from sqlalchemy import create_engine, text
from Website.database.database_creater import db_url

def add_two_fa_column():
    engine = create_engine(db_url)
    with engine.connect() as conn:
        # Check if column exists first to avoid errors
        result = conn.execute(text("PRAGMA table_info(users)"))
        columns = [row[1] for row in result.fetchall()]
        
        if 'two_fa_auth' not in columns:
            print("Adding 'two_fa_auth' column to users table...")
            conn.execute(text("ALTER TABLE users ADD COLUMN two_fa_auth BOOLEAN DEFAULT 1"))
            conn.commit()
            print("Column added successfully!")
        else:
            print("Column 'two_fa_auth' already exists.")

if __name__ == "__main__":
    add_two_fa_column()
