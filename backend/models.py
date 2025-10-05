from sqlalchemy import Boolean, Column, Integer, String, DateTime, Date, ForeignKey
from sqlalchemy.orm import relationship
import datetime
from .database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    is_active = Column(Boolean, default=True)
    streaks = relationship("Streak", back_populates="owner", cascade="all, delete-orphan")
    neuro_logs = relationship("NeuroLog", back_populates="owner", cascade="all, delete-orphan")
    daily_challenges = relationship("DailyChallenge", back_populates="user", cascade="all, delete-orphan")
    custom_habits = relationship("CustomHabit", back_populates="owner", cascade="all, delete-orphan")
    fused_logs = relationship("FusedLog", back_populates="owner", cascade="all, delete-orphan")
    care_plan = relationship("CarePlan", back_populates="owner", uselist=False, cascade="all, delete-orphan")

class Streak(Base):
    __tablename__ = "streaks"
    id = Column(Integer, primary_key=True, index=True)
    current_streak = Column(Integer, default=0)
    longest_streak = Column(Integer, default=0)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    owner = relationship("User", back_populates="streaks")

class NeuroLog(Base):
    __tablename__ = "neuro_logs"
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, index=True, default=datetime.datetime.utcnow)
    state = Column(String, index=True)
    intent = Column(String)
    generated_message = Column(String)
    user_id = Column(Integer, ForeignKey("users.id"))
    owner = relationship("User", back_populates="neuro_logs")

class DailyChallenge(Base):
    __tablename__ = "daily_challenges"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    date = Column(Date, index=True, default=datetime.date.today)
    description = Column(String, nullable=False)
    completed = Column(Boolean, default=False)
    user = relationship("User", back_populates="daily_challenges")

class CustomHabit(Base):
    __tablename__ = "custom_habits"
    id = Column(Integer, primary_key=True, index=True)
    description = Column(String, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"))
    owner = relationship("User", back_populates="custom_habits")

class FusedLog(Base):
    __tablename__ = "fused_logs"
    id = Column(Integer, primary_key=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    transcribed_intent = Column(String)
    detected_emotion = Column(String)
    fused_message = Column(String)
    user_id = Column(Integer, ForeignKey("users.id"))
    owner = relationship("User", back_populates="fused_logs")

class CarePlan(Base):
    __tablename__ = "care_plans"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    description = Column(String, default="Daily Rehabilitation Plan")
    owner = relationship("User", back_populates="care_plan")
    activities = relationship("CarePlanActivity", back_populates="plan", cascade="all, delete-orphan")

class CarePlanActivity(Base):
    __tablename__ = "care_plan_activities"
    id = Column(Integer, primary_key=True)
    plan_id = Column(Integer, ForeignKey("care_plans.id"))
    time = Column(String)
    description = Column(String)
    plan = relationship("CarePlan", back_populates="activities")