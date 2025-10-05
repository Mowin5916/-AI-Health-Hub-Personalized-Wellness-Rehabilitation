from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import timedelta, date

from . import crud, models, schemas, auth, ai_core, security
from .database import engine, get_db
from .dependencies import get_current_user

models.Base.metadata.create_all(bind=engine)
app = FastAPI()

app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_credentials=True,
    allow_methods=["*"], allow_headers=["*"],
)

@app.post("/auth/signup", response_model=schemas.User)
def create_user_endpoint(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_username(db, user.username)
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    return crud.create_user(db, user)

@app.post("/auth/login", response_model=schemas.Token)
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = auth.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Incorrect username or password", headers={"WWW-Authenticate": "Bearer"})
    access_token = security.create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/habit/streaks", response_model=schemas.Streak)
def read_user_streaks(current_user: schemas.User = Depends(get_current_user), db: Session = Depends(get_db)):
    return crud.get_user_streaks(db, current_user.id)

@app.post("/habit/coach", response_model=schemas.HabitCoachResponse)
async def get_habit_coach_response(req: schemas.HabitCoachRequest, current_user: schemas.User = Depends(get_current_user)):
    chain = ai_core.get_habit_coach_chain()
    if not chain: raise HTTPException(status_code=503, detail="AI model not available.")
    response = await chain.ainvoke(req.message)
    return {"response": response}

@app.post("/habits", response_model=schemas.CustomHabit)
def create_habit(habit: schemas.CustomHabitCreate, current_user: schemas.User = Depends(get_current_user), db: Session = Depends(get_db)):
    return crud.create_custom_habit(db=db, habit=habit, user_id=current_user.id)

@app.get("/habits", response_model=list[schemas.CustomHabit])
def read_habits(current_user: schemas.User = Depends(get_current_user), db: Session = Depends(get_db)):
    return crud.get_custom_habits_by_user(user_id=current_user.id, db=db)

@app.delete("/habits/{habit_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_habit(habit_id: int, current_user: schemas.User = Depends(get_current_user), db: Session = Depends(get_db)):
    success = crud.delete_custom_habit(db=db, habit_id=habit_id, user_id=current_user.id)
    if not success:
        raise HTTPException(status_code=404, detail="Habit not found")
    return

@app.get("/challenge/calendar", response_model=list[schemas.DailyChallenge])
def get_challenge_calendar(current_user: schemas.User = Depends(get_current_user), db: Session = Depends(get_db)):
    return crud.get_challenges_calendar(db, current_user.id)

@app.get("/challenge/today", response_model=schemas.DailyChallenge)
async def get_todays_challenge(current_user: schemas.User = Depends(get_current_user), db: Session = Depends(get_db)):
    today = date.today()
    challenge = db.query(models.DailyChallenge).filter_by(user_id=current_user.id, date=today).first()
    if challenge: return challenge

    custom_habits = crud.get_custom_habits_by_user(db, current_user.id)
    habit_list = [h.description for h in custom_habits]
    
    description = ""
    if not habit_list:
        description = ai_core.get_random_micro_challenge()
    else:
        chain = ai_core.get_personalized_challenge_chain()
        if chain:
            description = await chain.ainvoke({"custom_habits": ", ".join(habit_list)})
        else:
            description = ai_core.get_random_micro_challenge()

    return crud.create_challenge_for_date(db, current_user.id, today, description.strip())

@app.post("/challenge/complete/{challenge_id}", response_model=schemas.StreakUpdateResponse)
def complete_challenge(challenge_id: int, db: Session = Depends(get_db), current_user: schemas.User = Depends(get_current_user)):
    challenge, streaks = crud.mark_challenge_completed(db, challenge_id, current_user.id)
    if not challenge:
        raise HTTPException(status_code=404, detail="Challenge not found or already completed")
    return {"challenge": challenge, "streaks": streaks}

@app.get("/neuro/state")
def get_neuro_state(current_user: schemas.User = Depends(get_current_user)):
    return {"state": ai_core.classify_neuro_state()}

@app.post("/neuro/translate", response_model=schemas.NeuroLog)
async def translate_neuro_intent(
    req: schemas.NeuroTranslateRequest,
    language: str = "English",
    db: Session = Depends(get_db),
    current_user: schemas.User = Depends(get_current_user)
):
    chain = ai_core.get_neuro_translator_chain()
    if not chain: raise HTTPException(status_code=503, detail="AI model not available.")
    
    message = await chain.ainvoke({"intent": req.intent, "state": req.state, "language": language})
    log_entry = schemas.NeuroLogCreate(state=req.state, intent=req.intent, generated_message=message)
    return crud.create_neuro_log(db, log_entry, current_user.id)

@app.get("/neuro/logs", response_model=list[schemas.NeuroLog])
def get_user_neuro_logs(current_user: schemas.User = Depends(get_current_user), db: Session = Depends(get_db)):
    return crud.get_neuro_logs_by_user(db, current_user.id)

@app.post("/neuro/fuse_speech", response_model=schemas.FusedSpeechResponse)
async def fuse_speech_from_audio(
    file: UploadFile = File(...),
    current_user: schemas.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    audio_bytes = await file.read()
    
    intent = ai_core.transcribe_audio_intent(audio_bytes)
    emotion = ai_core.recognize_speech_emotion(audio_bytes)
    
    fusion_chain = ai_core.get_fusion_chain()
    if not fusion_chain: raise HTTPException(status_code=503, detail="AI model not available.")
    
    fused_message = await fusion_chain.ainvoke({"intent": intent, "emotion": emotion})
    
    crud.create_fused_log(db, current_user.id, intent, emotion, fused_message)
    
    return {"transcribed_intent": intent, "detected_emotion": emotion, "fused_message": fused_message.strip()}

@app.get("/careplan", response_model=schemas.CarePlan)
def get_care_plan(current_user: schemas.User = Depends(get_current_user), db: Session = Depends(get_db)):
    return crud.get_or_create_care_plan(db, user_id=current_user.id)

@app.post("/careplan/suggest_tweak", response_model=schemas.TweakSuggestion)
async def suggest_care_plan_tweak(
    req: schemas.TweakRequest,
    current_user: schemas.User = Depends(get_current_user)
):
    chain = ai_core.get_care_tweak_chain()
    if not chain: raise HTTPException(status_code=503, detail="AI model not available.")
    
    response_text = await chain.ainvoke({"activity": req.activity_description, "state": req.current_state})
    
    try:
        suggestion_part, reason_part = response_text.split('|')
        suggestion = suggestion_part.replace("Suggestion:", "").strip()
        reason = reason_part.replace("Reason:", "").strip()
        return {"suggestion": suggestion, "reason": reason}
    except ValueError:
        return {"suggestion": response_text.strip(), "reason": "No specific reason provided."}

@app.get("/stats/completion", response_model=schemas.CompletionStats)
def get_stats(current_user: schemas.User = Depends(get_current_user), db: Session = Depends(get_db)):
    return crud.get_completion_stats(db, user_id=current_user.id)