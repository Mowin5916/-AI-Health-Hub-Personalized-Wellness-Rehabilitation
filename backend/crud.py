from sqlalchemy.orm import Session
from . import models, schemas, security, content_library  # Add content_library to imports
from datetime import date, timedelta
import random

def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()

def create_user(db: Session, user: schemas.UserCreate):
    hashed_password = security.get_password_hash(user.password)
    db_user = models.User(username=user.username, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    create_user_streaks(db, db_user.id)
    return db_user

def get_user_streaks(db: Session, user_id: int):
    return db.query(models.Streak).filter(models.Streak.user_id == user_id).first()

def create_user_streaks(db: Session, user_id: int):
    db_streaks = models.Streak(user_id=user_id, current_streak=0, longest_streak=0)
    db.add(db_streaks)
    db.commit()
    db.refresh(db_streaks)
    return db_streaks

def create_neuro_log(db: Session, log: schemas.NeuroLogCreate, user_id: int):
    db_log = models.NeuroLog(**log.model_dump(), user_id=user_id)
    db.add(db_log)
    db.commit()
    db.refresh(db_log)
    return db_log

def get_neuro_logs_by_user(db: Session, user_id: int, skip: int = 0, limit: int = 100):
    return db.query(models.NeuroLog).filter(models.NeuroLog.user_id == user_id)\
        .order_by(models.NeuroLog.timestamp.desc()).offset(skip).limit(limit).all()

def create_custom_habit(db: Session, habit: schemas.CustomHabitCreate, user_id: int):
    db_habit = models.CustomHabit(**habit.model_dump(), user_id=user_id)
    db.add(db_habit)
    db.commit()
    db.refresh(db_habit)
    return db_habit

def get_custom_habits_by_user(db: Session, user_id: int):
    return db.query(models.CustomHabit).filter(models.CustomHabit.user_id == user_id).all()

def delete_custom_habit(db: Session, habit_id: int, user_id: int):
    db_habit = db.query(models.CustomHabit).filter_by(id=habit_id, user_id=user_id).first()
    if db_habit:
        db.delete(db_habit)
        db.commit()
        return True
    return False

def create_challenge_for_date(db: Session, user_id: int, challenge_date: date, description: str):
    existing = db.query(models.DailyChallenge).filter_by(user_id=user_id, date=challenge_date).first()
    if existing:
        return existing
    challenge = models.DailyChallenge(user_id=user_id, date=challenge_date, description=description)
    db.add(challenge)
    db.commit()
    db.refresh(challenge)
    return challenge

def get_challenges_calendar(db: Session, user_id: int):
    return db.query(models.DailyChallenge).filter_by(user_id=user_id)\
        .order_by(models.DailyChallenge.date).all()

def mark_challenge_completed(db: Session, challenge_id: int, user_id: int):
    challenge = db.query(models.DailyChallenge).filter_by(id=challenge_id, user_id=user_id).first()
    if not challenge or challenge.completed:
        return None, None

    challenge.completed = True
    streaks = get_user_streaks(db, user_id)
    
    yesterday = challenge.date - timedelta(days=1)
    yesterday_challenge = db.query(models.DailyChallenge)\
        .filter_by(user_id=user_id, date=yesterday, completed=True).first()

    if yesterday_challenge:
        streaks.current_streak += 1
    else:
        streaks.current_streak = 1
        
    if streaks.current_streak > streaks.longest_streak:
        streaks.longest_streak = streaks.current_streak

    db.commit()
    db.refresh(challenge)
    db.refresh(streaks)
    
    return challenge, streaks

def get_completion_stats(db: Session, user_id: int):
    all_challenges = db.query(models.DailyChallenge)\
        .filter(models.DailyChallenge.user_id == user_id, models.DailyChallenge.date <= date.today())\
        .order_by(models.DailyChallenge.date).all()
    
    if not all_challenges:
        return schemas.CompletionStats(total_challenges=0, completed_challenges=0, completion_rate=0.0, history=[])

    completed_count = sum(1 for c in all_challenges if c.completed)
    total_count = len(all_challenges)
    completion_rate = (completed_count / total_count) * 100 if total_count > 0 else 0

    history = [{"date": c.date.isoformat(), "completed": c.completed} for c in all_challenges]
    
    return schemas.CompletionStats(
        total_challenges=total_count,
        completed_challenges=completed_count,
        completion_rate=round(completion_rate, 2),
        history=history
    )

def create_fused_log(db: Session, user_id: int, intent: str, emotion: str, message: str):
    db_log = models.FusedLog(
        user_id=user_id,
        transcribed_intent=intent,
        detected_emotion=emotion,
        fused_message=message
    )
    db.add(db_log)
    db.commit()
    db.refresh(db_log)
    return db_log

def get_or_create_care_plan(db: Session, user_id: int):
    plan = db.query(models.CarePlan).filter_by(user_id=user_id).first()
    if not plan:
        plan = models.CarePlan(user_id=user_id)
        db.add(plan)
        default_activities = [
            models.CarePlanActivity(time="10:00 AM", description="30 minutes of speech therapy exercises."),
            models.CarePlanActivity(time="02:00 PM", description="20-minute assisted walk for physical therapy."),
            models.CarePlanActivity(time="04:00 PM", description="15 minutes of cognitive puzzles."),
        ]
        plan.activities.extend(default_activities)
        db.commit()
        db.refresh(plan)
    return plan

def get_or_create_care_plan(db: Session, user_id: int):
    plan = db.query(models.CarePlan).filter_by(user_id=user_id).first()
    if not plan:
        plan = models.CarePlan(user_id=user_id, description="Comprehensive Daily Rehabilitation Plan")
        db.add(plan)
        
        # Create activities from the detailed content library
        for activity_data in content_library.REHABILITATION_PLAN_ACTIVITIES:
            activity = models.CarePlanActivity(
                time=activity_data["time"],
                description=activity_data["description"]
            )
            plan.activities.append(activity)
            
        db.commit()
        db.refresh(plan)
    return plan