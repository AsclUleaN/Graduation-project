from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# 改为同步驱动 sqlite:///
DATABASE_URL = "sqlite:///./locker.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
