from sqlalchemy import create_engine, text
from Website.database.database_creater import db_url

def add_edited_column():
    engine = create_engine(db_url)
    with engine.connect() as conn:
        # Check if column exists first to avoid errors
        result = conn.execute(text("PRAGMA table_info(chat_messages)"))
        columns = [row[1] for row in result.fetchall()]
        
        if 'edited' not in columns:
            print("Adding 'edited' column to chat_messages table...")
            conn.execute(text("ALTER TABLE chat_messages ADD COLUMN edited BOOLEAN DEFAULT 0"))
            conn.commit()
            print("Column added successfully!")
        else:
            print("Column 'edited' already exists.")

if __name__ == "__main__":
    add_edited_column()