
from sqlalchemy import Column, Integer, String, Float, Date
from Final_project.database.database import Base

class Feedback_text(Base):
    __tablename__ = "student_feedback"
    comment_id = Column(Integer, primary_key=True, index = True, autoincrement=True)
    course_code = Column(String)
    season = Column(String)
    rating = Column(Integer)
    clean_feedback = Column(String)
    label = Column(String)
