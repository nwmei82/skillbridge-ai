
from app.db.base import Base
from app.db.session import engine

# Import all models to register them with SQLAlchemy
from app.models import (
    User,
    Resume,
    ResumeSkill,
    Job,
    JobSkill,
    SkillEmbedding,
)


def init_db():
    print("Creating database tables...")

    Base.metadata.create_all(bind=engine)

    print("Database tables created successfully!")


if __name__ == "__main__":
    try:
        init_db()
    finally:
        engine.dispose()
