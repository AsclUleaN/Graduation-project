from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, func, Boolean
from database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    password = Column(String)
    name = Column(String)
    user_id = Column(String, unique=True, index=True)  # 用户编号
    phone = Column(String, nullable=True)
    status = Column(String, default="pending")  # pending, approved, rejected
    created_at = Column(DateTime, server_default=func.now())

class Locker(Base):
    __tablename__ = "lockers"
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String, unique=True, index=True)  # C01~C060
    size_type = Column(String, default="M")  # S(小), M(中), L(大)
    status = Column(String, default="empty")  # empty, occupied

class Item(Base):
    __tablename__ = "items"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    size = Column(String, default="M")  # S(小), M(中), L(大)
    locker_id = Column(Integer, ForeignKey("lockers.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    stored_at = Column(DateTime, server_default=func.now())
    retrieved_at = Column(DateTime, nullable=True)
    status = Column(String, default="stored")  # stored, retrieved, forced_retrieved

class Message(Base):
    __tablename__ = "messages"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    title = Column(String)
    content = Column(String)
    sent_at = Column(DateTime, server_default=func.now())
    is_read = Column(Boolean, default=False)
