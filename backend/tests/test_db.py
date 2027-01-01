
import sys
from pathlib import Path

# Add backend directory to Python path
BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from sqlalchemy import text
from app.db.session import engine


def test_neon_connection():
    with engine.connect() as connection:
        result = connection.execute(text("SELECT version()"))
        version = result.scalar()

        print("\nConnected to Neon successfully!")
        print(version)


if __name__ == "__main__":
    try:
        test_neon_connection()
    except Exception as error:
        print("\nConnection failed!")
        print(type(error).__name__, error)
    finally:
        engine.dispose()
