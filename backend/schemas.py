from pydantic import BaseModel, Field
from typing import Optional, List
import datetime

# --- Token ---
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

# --- User ---
class UserBase(BaseModel):
    username: str

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int
    is_active: bool

    class Config:
        from_attributes = True

# --- Streak ---
class Streak(BaseModel):
    current_streak: int
    longest_streak: int

    class Config:
        from_attributes = True

# --- Neuro ---
class NeuroLogBase(BaseModel):
    state: str
    intent: str
    generated_message: str

class NeuroLogCreate(NeuroLogBase):
    pass

class NeuroLog(NeuroLogBase):
    id: int
    timestamp: datetime.datetime # Use explicit type
    user_id: int

    class Config:
        from_attributes = True

class NeuroTranslateRequest(BaseModel):
    state: str
    intent: str

# --- Habit Coach ---
class HabitCoachRequest(BaseModel):
    message: str

class HabitCoachResponse(BaseModel):
    response: str

# --- Custom Habit ---
class CustomHabitBase(BaseModel):
    description: str

class CustomHabitCreate(CustomHabitBase):
    pass

class CustomHabit(CustomHabitBase):
    id: int
    user_id: int

    class Config:
        from_attributes = True

# --- Daily Challenge ---
class DailyChallengeBase(BaseModel):
    description: str
    completed: bool = False
    # Use explicit type datetime.date to avoid name clash
    date: datetime.date = Field(default_factory=datetime.date.today)

class DailyChallengeCreate(DailyChallengeBase):
    pass

class DailyChallenge(DailyChallengeBase):
    id: int
    user_id: int

    class Config:
        from_attributes = True

# --- Responses ---
class StreakUpdateResponse(BaseModel):
    challenge: DailyChallenge
    streaks: Streak

class CompletionStats(BaseModel):
    total_challenges: int
    completed_challenges: int
    completion_rate: float
    history: list[dict]

class FusedSpeechResponse(BaseModel):
    transcribed_intent: str
    detected_emotion: str
    fused_message: str

# --- Care Plan ---
class CarePlanActivityBase(BaseModel):
    time: str
    description: str

class CarePlanActivity(CarePlanActivityBase):
    id: int
    class Config:
        from_attributes = True

class CarePlan(BaseModel):
    id: int
    description: str
    activities: List[CarePlanActivity] = []
    class Config:
        from_attributes = True

class TweakRequest(BaseModel):
    activity_description: str
    current_state: str

class TweakSuggestion(BaseModel):
    suggestion: str
    reason: str    