from sqlalchemy import Column, DateTime, Integer, String, Float, ForeignKey, Date, Enum as SQLAlchemyEnum, Text, Boolean, UniqueConstraint, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.orm import declarative_base
import enum

# Create the Base class that all models will inherit from
Base = declarative_base()

class UserRole(enum.Enum):
    SUPERUSER = 'superuser'
    ADMIN = 'admin'
    USER = 'user'

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(SQLAlchemyEnum(UserRole), nullable=False, default=UserRole.USER)
    created_at = Column(DateTime, server_default=func.now())

class StudentInfo(Base):
    __tablename__ = "student_info"
    id = Column(Integer, primary_key=True)
    academic_year = Column(String, nullable=False)
    class_name = Column(String, nullable=False)
    section = Column(String, nullable=False)
    full_name = Column(String, nullable=False)
    nationality = Column(String, nullable=True)
    place_of_birth = Column(String, nullable=True)
    date_of_birth_day = Column(String, nullable=True)
    date_of_birth_month = Column(String, nullable=True)
    date_of_birth_year = Column(String, nullable=True)

    islamic_max = Column(String, nullable=True)
    islamic_edu_sem1 = Column(String, nullable=True)
    islamic_edu_sem2 = Column(String, nullable=True)
    islamic_edu_avg = Column(String, nullable=True)

    arabic_max = Column(String, nullable=True)
    arabic_lang_sem1 = Column(String, nullable=True)
    arabic_lang_sem2 = Column(String, nullable=True)
    arabic_lang_avg = Column(String, nullable=True)

    english_max = Column(String, nullable=True)
    english_lang_sem1 = Column(String, nullable=True)
    english_lang_sem2 = Column(String, nullable=True)
    english_lang_avg = Column(String, nullable=True)

    math_max = Column(String, nullable=True)
    math_sem1 = Column(String, nullable=True)
    math_sem2 = Column(String, nullable=True)
    math_avg = Column(String, nullable=True)

    social_studies_max = Column(String, nullable=True)
    social_studies_sem1 = Column(String, nullable=True)
    social_studies_sem2 = Column(String, nullable=True)
    social_studies_avg = Column(String, nullable=True)

    science_max = Column(String, nullable=True)
    science_sem1 = Column(String, nullable=True)
    science_sem2 = Column(String, nullable=True)
    science_avg = Column(String, nullable=True)

    art_max = Column(String, nullable=True)
    art_sem1 = Column(String, nullable=True)
    art_sem2 = Column(String, nullable=True)
    art_avg = Column(String, nullable=True)

    sports_max = Column(String, nullable=True)
    sports_sem1 = Column(String, nullable=True)
    sports_sem2 = Column(String, nullable=True)
    sports_avg = Column(String, nullable=True)

    craft_max = Column(String, nullable=True)
    craft_sem1 = Column(String, nullable=True)
    craft_sem2 = Column(String, nullable=True)
    craft_avg = Column(String, nullable=True)

    computer_max = Column(String, nullable=True)
    computer_sem1 = Column(String, nullable=True)
    computer_sem2 = Column(String, nullable=True)
    computer_avg = Column(String, nullable=True)

    discipline = Column(String, nullable=True) ####
    absence_days = Column(String, nullable=True)
    total_year_days = Column(String, nullable=True)

    total = Column(String, nullable=True)
    average = Column(String, nullable=True)

    result = Column(String, nullable=True)

    teacher_sem1 = Column(String, nullable=True)
    principal_sem1 = Column(String, nullable=True)
    sem1_date = Column(String, nullable=True)
    teacher_sem2 = Column(String, nullable=True)
    principal_sem2 = Column(String, nullable=True)
    sem2_date = Column(String, nullable=True)

    teacher_notes = Column(String, nullable=True)

    repeat_date = Column(String, nullable=True)
    next_year_start_date = Column(String, nullable=True)
    next_academic_year = Column(String, nullable=True)

    finance_max = Column(String, nullable=True)
    finance_sem1 = Column(String, nullable=True)
    finance_sem2 = Column(String, nullable=True)
    finance_avg = Column(String, nullable=True)

class School(Base):
    __tablename__ = "schools"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    region = Column(String, nullable=False)
