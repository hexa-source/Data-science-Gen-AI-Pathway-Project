
import uvicorn
from fastapi import FastAPI, Query, Depends
from Final_project.api.schemas import feature
from Final_project.api.schemas import outlet
from Final_project.api.predictor import classify_feedback
from sqlalchemy.orm import Session
from Final_project.database.model import Feedback_text
from Final_project.database.database import engine, Base, get_db 

Base.metadata.create_all(bind = engine)

app = FastAPI(title = "Student Feedback Dashboard", version = "1.0")

@app.get("/")
async def root():
    return {"message": "Welcome to the Student Feedback Dashboard API!"}

@app.post("/classify")
async def classify(payload: outlet, db:Session = Depends(get_db)):
    prediction = classify_feedback(payload.model_dump(exclude={"course_code", "season", "rating"}))
    segment = prediction["Prediction"]
    text_feature = Feedback_text(course_code = payload.course_code,
                            season = payload.season,
                            rating = payload.rating,
                            clean_feedback = payload.clean_feedback,
                            
                            label = segment)

    db.add(text_feature)
    db.commit()
    db.refresh(text_feature)

    return {"label": segment}




if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000)
