from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, scoped_session, joinedload
from database.db_config import DATABASE_CONFIG
from database.models import Base, StudentInfo, School, User, UserRole
from contextlib import contextmanager
from PyQt6.QtSql import QSqlDatabase
from PyQt6.QtCore import pyqtSignal, QObject
import os
import json
import datetime


class DataChangeNotifier(QObject):
    data_changed = pyqtSignal(str)  # Signal now includes a string parameter to indicate what changed

notifier = DataChangeNotifier()

class DataManager:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DataManager, cls).__new__(cls)
            # Don't initialize here, wait for login
            cls._instance.engine = None
            cls._instance.Session = None
            cls._instance.qt_db = None
            cls._instance._initialize_database()
        return cls._instance

    def __init__(self):
        self.current_user = None
        self.engine = None
        self.Session = None  
        self.qt_db = None

    def _initialize_database(self):
        """Initialize database connection or create if it doesn't exist"""
        # This just sets up initial configuration but doesn't connect yet
        # Actual connection happens at login time
        self._create_database()

    def _create_database(self):
        """Handle SQLite database creation and initial setup"""
        # Use the path from DATABASE_CONFIG
        db_path = DATABASE_CONFIG['path']
        
        # Ensure database directory exists
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        
        # Create SQLite database and tables
        self.engine = create_engine(f'sqlite:///{db_path}')
        Base.metadata.create_all(self.engine)
        
        # Create session factory
        self.Session = scoped_session(sessionmaker(bind=self.engine))
        
        # If no users exist, create default admin
        with self.Session() as session:
            if not session.query(User).first():
                admin_user = User(
                    username='admin',
                    password_hash='123',  # Simple plain text password
                    role=UserRole.SUPERUSER
                )
                session.add(admin_user)
                session.commit()
                print("Default admin user created: username='admin', password='123'")

    def initialize_qt_connection(self, username, password):
        """Initialize Qt SQL connection"""
        if self.qt_db:
            self.qt_db.close()
        
        self.qt_db = self._create_qt_connection(username, password)
        
        # Also initialize SQLAlchemy connection
        self.initialize_sqlalchemy_connection(username, password)
        
        if not self.qt_db or not self.qt_db.isOpen():
            raise Exception("Failed to open database connection")

    def _create_qt_connection(self, username, password):
        if DATABASE_CONFIG['type'] == 'sqlite':
            db = QSqlDatabase.addDatabase('QSQLITE')
            db.setDatabaseName(DATABASE_CONFIG['path'])
        else:
            # Keep existing PostgreSQL logic
            db = QSqlDatabase.addDatabase('QPSQL')
            db.setHostName(DATABASE_CONFIG['postgres']['host'])
            db.setPort(int(DATABASE_CONFIG['postgres']['port']))
            db.setDatabaseName(DATABASE_CONFIG['postgres']['database'])
            db.setUserName(username)
            db.setPassword(password)
        
        if not db.open():
            raise Exception(f"Could not open database: {db.lastError().text()}")
        return db

    def initialize_sqlalchemy_connection(self, username, password):
        """Initialize SQLAlchemy connection"""
        try:
            if DATABASE_CONFIG['type'] == 'sqlite':
                conn_str = f"sqlite:///{DATABASE_CONFIG['path']}"
            else:
                # Keep existing PostgreSQL logic
                conn_str = f"postgresql://{username}:{password}@{DATABASE_CONFIG['postgres']['host']}:{DATABASE_CONFIG['postgres']['port']}/{DATABASE_CONFIG['postgres']['database']}"
            
            self.engine = create_engine(conn_str)
            self.Session = scoped_session(sessionmaker(bind=self.engine))
            
        except Exception as e:
            raise Exception(f"Failed to initialize database connection: {str(e)}")

    def get_qt_db(self):
        if not self.qt_db or not self.qt_db.isOpen():
            raise RuntimeError("Database connection not initialized. Please login first.")
        return self.qt_db

    @contextmanager
    def session_scope(self):
        """Provide a transactional scope around a series of operations."""
        if not self.Session:
            raise RuntimeError("SQLAlchemy session not initialized. Please login first.")
            
        session = self.Session()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            raise
        finally:
            session.close()
        


    def create_student_info(self,
        academic_year, class_name, section, full_name, nationality, place_of_birth,
        date_of_birth_day, date_of_birth_month, date_of_birth_year,
        islamic_max, islamic_edu_sem1, islamic_edu_sem2, islamic_edu_avg,
        arabic_max, arabic_lang_sem1, arabic_lang_sem2, arabic_lang_avg,
        english_max, english_lang_sem1, english_lang_sem2, english_lang_avg,
        math_max, math_sem1, math_sem2, math_avg,
        social_studies_max, social_studies_sem1, social_studies_sem2, social_studies_avg,
        science_max, science_sem1, science_sem2, science_avg,
        art_max, art_sem1, art_sem2, art_avg,
        sports_max, sports_sem1, sports_sem2, sports_avg,
        craft_max, craft_sem1, craft_sem2, craft_avg,
        computer_max, computer_sem1, computer_sem2, computer_avg,
        discipline, absence_days, total_year_days,
        total, average,
        result,
        teacher_sem1, principal_sem1, sem1_date,
        teacher_sem2, principal_sem2, sem2_date,
        teacher_notes,
        repeat_date, next_year_start_date, next_academic_year
    ):
        with self.session_scope() as session:
            student_info = StudentInfo(
                academic_year=academic_year,
                class_name=class_name,
                section=section,
                full_name=full_name,
                nationality=nationality,
                place_of_birth=place_of_birth,
                date_of_birth_day=date_of_birth_day,
                date_of_birth_month=date_of_birth_month,
                date_of_birth_year=date_of_birth_year,
                islamic_max=islamic_max,
                islamic_edu_sem1=islamic_edu_sem1,
                islamic_edu_sem2=islamic_edu_sem2,
                islamic_edu_avg=islamic_edu_avg,
                arabic_max=arabic_max,
                arabic_lang_sem1=arabic_lang_sem1,
                arabic_lang_sem2=arabic_lang_sem2,
                arabic_lang_avg=arabic_lang_avg,
                english_max=english_max,
                english_lang_sem1=english_lang_sem1,
                english_lang_sem2=english_lang_sem2,
                english_lang_avg=english_lang_avg,
                math_max=math_max,
                math_sem1=math_sem1,
                math_sem2=math_sem2,
                math_avg=math_avg,
                social_studies_max=social_studies_max,
                social_studies_sem1=social_studies_sem1,
                social_studies_sem2=social_studies_sem2,
                social_studies_avg=social_studies_avg,
                science_max=science_max,
                science_sem1=science_sem1,
                science_sem2=science_sem2,
                science_avg=science_avg,
                art_max=art_max,
                art_sem1=art_sem1,
                art_sem2=art_sem2,
                art_avg=art_avg,
                sports_max=sports_max,
                sports_sem1=sports_sem1,
                sports_sem2=sports_sem2,
                sports_avg=sports_avg,
                craft_max=craft_max,
                craft_sem1=craft_sem1,
                craft_sem2=craft_sem2,
                craft_avg=craft_avg,
                computer_max=computer_max,
                computer_sem1=computer_sem1,
                computer_sem2=computer_sem2,
                computer_avg=computer_avg,
                discipline=discipline,
                absence_days=absence_days,
                total_year_days=total_year_days,
                total=total,
                average=average,
                result=result,
                teacher_sem1=teacher_sem1,
                principal_sem1=principal_sem1,
                sem1_date=sem1_date,
                teacher_sem2=teacher_sem2,
                principal_sem2=principal_sem2,
                sem2_date=sem2_date,
                teacher_notes=teacher_notes,
                repeat_date=repeat_date,
                next_year_start_date=next_year_start_date,
                next_academic_year=next_academic_year
            )
            session.add(student_info)
            session.flush()
            # Create a new StudentInfo instance with the same attributes
            # This ensures we're not using the SQLAlchemy object outside the session
            new_student_info = StudentInfo(
                academic_year=academic_year,
                class_name=class_name,
                section=section,
                full_name=full_name,
                nationality=nationality,
                place_of_birth=place_of_birth,
                date_of_birth_day=date_of_birth_day,
                date_of_birth_month=date_of_birth_month,
                date_of_birth_year=date_of_birth_year,
                islamic_max=islamic_max,
                islamic_edu_sem1=islamic_edu_sem1,
                islamic_edu_sem2=islamic_edu_sem2,
                islamic_edu_avg=islamic_edu_avg,
                arabic_max=arabic_max,
                arabic_lang_sem1=arabic_lang_sem1,
                arabic_lang_sem2=arabic_lang_sem2,
                arabic_lang_avg=arabic_lang_avg,
                english_max=english_max,
                english_lang_sem1=english_lang_sem1,
                english_lang_sem2=english_lang_sem2,
                english_lang_avg=english_lang_avg,
                math_max=math_max,
                math_sem1=math_sem1,
                math_sem2=math_sem2,
                math_avg=math_avg,
                social_studies_max=social_studies_max,
                social_studies_sem1=social_studies_sem1,
                social_studies_sem2=social_studies_sem2,
                social_studies_avg=social_studies_avg,
                science_max=science_max,
                science_sem1=science_sem1,
                science_sem2=science_sem2,
                science_avg=science_avg,
                art_max=art_max,
                art_sem1=art_sem1,
                art_sem2=art_sem2,
                art_avg=art_avg,
                sports_max=sports_max,
                sports_sem1=sports_sem1,
                sports_sem2=sports_sem2,
                sports_avg=sports_avg,
                craft_max=craft_max,
                craft_sem1=craft_sem1,
                craft_sem2=craft_sem2,
                craft_avg=craft_avg,
                computer_max=computer_max,
                computer_sem1=computer_sem1,
                computer_sem2=computer_sem2,
                computer_avg=computer_avg,
                discipline=discipline,
                absence_days=absence_days,
                total_year_days=total_year_days,
                total=total,
                average=average,
                result=result,
                teacher_sem1=teacher_sem1,
                principal_sem1=principal_sem1,
                sem1_date=sem1_date,
                teacher_sem2=teacher_sem2,
                principal_sem2=principal_sem2,
                sem2_date=sem2_date,
                teacher_notes=teacher_notes,
                repeat_date=repeat_date,
                next_year_start_date=next_year_start_date,
                next_academic_year=next_academic_year
            )
        notifier.data_changed.emit("students")
        return new_student_info

    def get_students(self):
        with self.session_scope() as session:
            students = session.query(StudentInfo).all()
            # Create new StudentInfo instances with the same attributes
            new_students = [StudentInfo(
                academic_year=student.academic_year,
                class_name=student.class_name,
                section=student.section,
                full_name=student.full_name,
                nationality=student.nationality,
                place_of_birth=student.place_of_birth,
                date_of_birth_day=student.date_of_birth_day,
                date_of_birth_month=student.date_of_birth_month,
                date_of_birth_year=student.date_of_birth_year,
                islamic_max=student.islamic_max,
                islamic_edu_sem1=student.islamic_edu_sem1,
                islamic_edu_sem2=student.islamic_edu_sem2,
                islamic_edu_avg=student.islamic_edu_avg,
                arabic_max=student.arabic_max,
                arabic_lang_sem1=student.arabic_lang_sem1,
                arabic_lang_sem2=student.arabic_lang_sem2,
                arabic_lang_avg=student.arabic_lang_avg,
                english_max=student.english_max,
                english_lang_sem1=student.english_lang_sem1,
                english_lang_sem2=student.english_lang_sem2,
                english_lang_avg=student.english_lang_avg,
                math_max=student.math_max,
                math_sem1=student.math_sem1,
                math_sem2=student.math_sem2,
                math_avg=student.math_avg,
                social_studies_max=student.social_studies_max,
                social_studies_sem1=student.social_studies_sem1,
                social_studies_sem2=student.social_studies_sem2,
                social_studies_avg=student.social_studies_avg,
                science_max=student.science_max,
                science_sem1=student.science_sem1,
                science_sem2=student.science_sem2,
                science_avg=student.science_avg,
                art_max=student.art_max,
                art_sem1=student.art_sem1,
                art_sem2=student.art_sem2,
                art_avg=student.art_avg,
                sports_max=student.sports_max,
                sports_sem1=student.sports_sem1,
                sports_sem2=student.sports_sem2,
                sports_avg=student.sports_avg,
                craft_max=student.craft_max,
                craft_sem1=student.craft_sem1,
                craft_sem2=student.craft_sem2,
                craft_avg=student.craft_avg,
                computer_max=student.computer_max,
                computer_sem1=student.computer_sem1,
                computer_sem2=student.computer_sem2,
                computer_avg=student.computer_avg,
                discipline=student.discipline,
                absence_days=student.absence_days,
                total_year_days=student.total_year_days,
                total=student.total,
                average=student.average,
                result=student.result,
                teacher_sem1=student.teacher_sem1,
                principal_sem1=student.principal_sem1,
                sem1_date=student.sem1_date,
                teacher_sem2=student.teacher_sem2,
                principal_sem2=student.principal_sem2,
                sem2_date=student.sem2_date,
                teacher_notes=student.teacher_notes,
                repeat_date=student.repeat_date,
                next_year_start_date=student.next_year_start_date,
                next_academic_year=student.next_academic_year,
                finance_max=student.finance_max,
                finance_sem1=student.finance_sem1,
                finance_sem2=student.finance_sem2,
                finance_avg=student.finance_avg,
            ) for student in students]
        return new_students



    def get_student_info(self, student_id):
        with self.session_scope() as session:
            student = session.query(StudentInfo).filter(StudentInfo.id == student_id).first()
            if student:
                # Create a new StudentInfo instance with the same attributes
                return StudentInfo(id=student.id, 
                    academic_year=student.academic_year,
                    class_name=student.class_name,
                    section=student.section,
                    full_name=student.full_name,
                    nationality=student.nationality,
                    place_of_birth=student.place_of_birth,
                    date_of_birth_day=student.date_of_birth_day,
                    date_of_birth_month=student.date_of_birth_month,
                    date_of_birth_year=student.date_of_birth_year,
                    islamic_max=student.islamic_max,
                    islamic_edu_sem1=student.islamic_edu_sem1,
                    islamic_edu_sem2=student.islamic_edu_sem2,
                    islamic_edu_avg=student.islamic_edu_avg,
                    arabic_max=student.arabic_max,
                    arabic_lang_sem1=student.arabic_lang_sem1,
                    arabic_lang_sem2=student.arabic_lang_sem2,
                    arabic_lang_avg=student.arabic_lang_avg,
                    english_max=student.english_max,
                    english_lang_sem1=student.english_lang_sem1,
                    english_lang_sem2=student.english_lang_sem2,
                    english_lang_avg=student.english_lang_avg,
                    math_max=student.math_max,
                    math_sem1=student.math_sem1,
                    math_sem2=student.math_sem2,
                    math_avg=student.math_avg,
                    social_studies_max=student.social_studies_max,
                    social_studies_sem1=student.social_studies_sem1,
                    social_studies_sem2=student.social_studies_sem2,
                    social_studies_avg=student.social_studies_avg,
                    science_max=student.science_max,
                    science_sem1=student.science_sem1,
                    science_sem2=student.science_sem2,
                    science_avg=student.science_avg,
                    art_max=student.art_max,
                    art_sem1=student.art_sem1,
                    art_sem2=student.art_sem2,
                    art_avg=student.art_avg,
                    sports_max=student.sports_max,
                    sports_sem1=student.sports_sem1,
                    sports_sem2=student.sports_sem2,
                    sports_avg=student.sports_avg,
                    craft_max=student.craft_max,
                    craft_sem1=student.craft_sem1,
                    craft_sem2=student.craft_sem2,
                    craft_avg=student.craft_avg,
                    computer_max=student.computer_max,
                    computer_sem1=student.computer_sem1,
                    computer_sem2=student.computer_sem2,
                    computer_avg=student.computer_avg,
                    discipline=student.discipline,
                    absence_days=student.absence_days,
                    total_year_days=student.total_year_days,
                    total=student.total,
                    average=student.average,
                    result=student.result,
                    teacher_sem1=student.teacher_sem1,
                    principal_sem1=student.principal_sem1,
                    sem1_date=student.sem1_date,
                    teacher_sem2=student.teacher_sem2,
                    principal_sem2=student.principal_sem2,
                    sem2_date=student.sem2_date,
                    teacher_notes=student.teacher_notes,
                    repeat_date=student.repeat_date,
                    next_year_start_date=student.next_year_start_date,
                    next_academic_year=student.next_academic_year,
                    finance_max=student.finance_max,
                    finance_sem1=student.finance_sem1,
                    finance_sem2=student.finance_sem2,
                    finance_avg=student.finance_avg,
                )
            return None

    def edit_student_info(self, student_id, 
                academic_year,
                class_name,
                section,
                full_name,
                nationality,
                place_of_birth,
                date_of_birth_day,
                date_of_birth_month,
                date_of_birth_year,
                islamic_max,
                islamic_edu_sem1,
                islamic_edu_sem2,
                islamic_edu_avg,
                arabic_max,
                arabic_lang_sem1,
                arabic_lang_sem2,
                arabic_lang_avg,
                english_max,
                english_lang_sem1,
                english_lang_sem2,
                english_lang_avg,
                math_max,
                math_sem1,
                math_sem2,
                math_avg,
                social_studies_max,
                social_studies_sem1,
                social_studies_sem2,
                social_studies_avg,
                science_max,
                science_sem1,
                science_sem2,
                science_avg,
                art_max,
                art_sem1,
                art_sem2,
                art_avg,
                sports_max,
                sports_sem1,
                sports_sem2,
                sports_avg,
                craft_max,
                craft_sem1,
                craft_sem2,
                craft_avg,
                computer_max,
                computer_sem1,
                computer_sem2,
                computer_avg,
                discipline,
                absence_days,
                total_year_days,
                total,
                average,
                result,
                teacher_sem1,
                principal_sem1,
                sem1_date,
                teacher_sem2,
                principal_sem2,
                sem2_date,
                teacher_notes,
                repeat_date,
                next_year_start_date,
                next_academic_year,
                finance_max,
                finance_sem1,
                finance_sem2,
                finance_avg
                ):
        with self.session_scope() as session:
            student = session.query(StudentInfo).filter(StudentInfo.id == student_id).first()
            if student:
                student.academic_year = academic_year
                student.class_name = class_name
                student.section = section
                student.full_name = full_name
                student.nationality = nationality
                student.place_of_birth = place_of_birth
                student.date_of_birth_day = date_of_birth_day
                student.date_of_birth_month = date_of_birth_month
                student.date_of_birth_year = date_of_birth_year
                student.islamic_max = islamic_max
                student.islamic_edu_sem1 = islamic_edu_sem1
                student.islamic_edu_sem2 = islamic_edu_sem2
                student.islamic_edu_avg = islamic_edu_avg
                student.arabic_max = arabic_max
                student.arabic_lang_sem1 = arabic_lang_sem1
                student.arabic_lang_sem2 = arabic_lang_sem2
                student.arabic_lang_avg = arabic_lang_avg
                student.english_max = english_max
                student.english_lang_sem1 = english_lang_sem1
                student.english_lang_sem2 = english_lang_sem2
                student.english_lang_avg = english_lang_avg
                student.math_max = math_max
                student.math_sem1 = math_sem1
                student.math_sem2 = math_sem2
                student.math_avg = math_avg
                student.social_studies_max = social_studies_max
                student.social_studies_sem1 = social_studies_sem1
                student.social_studies_sem2 = social_studies_sem2
                student.social_studies_avg = social_studies_avg
                student.science_max = science_max
                student.science_sem1 = science_sem1
                student.science_sem2 = science_sem2
                student.science_avg = science_avg
                student.art_max = art_max
                student.art_sem1 = art_sem1
                student.art_sem2 = art_sem2
                student.art_avg = art_avg
                student.sports_max = sports_max
                student.sports_sem1 = sports_sem1
                student.sports_sem2 = sports_sem2
                student.sports_avg = sports_avg
                student.craft_max = craft_max
                student.craft_sem1 = craft_sem1
                student.craft_sem2 = craft_sem2
                student.craft_avg = craft_avg
                student.computer_max = computer_max
                student.computer_sem1 = computer_sem1
                student.computer_sem2 = computer_sem2
                student.computer_avg = computer_avg
                student.discipline = discipline
                student.absence_days = absence_days
                student.total_year_days = total_year_days
                student.total = total
                student.average = average
                student.result = result
                student.teacher_sem1 = teacher_sem1
                student.principal_sem1 = principal_sem1
                student.sem1_date = sem1_date
                student.teacher_sem2 = teacher_sem2
                student.principal_sem2 = principal_sem2
                student.sem2_date = sem2_date
                student.teacher_notes = teacher_notes
                student.repeat_date = repeat_date
                student.next_year_start_date = next_year_start_date
                student.next_academic_year = next_academic_year
                student.finance_max = finance_max
                student.finance_sem1 = finance_sem1
                student.finance_sem2 = finance_sem2
                student.finance_avg = finance_avg
                session.flush()
                # Create a new StudentInfo instance with the updated attributes
                updated_student = StudentInfo(id=student.id, 
                    academic_year=student.academic_year,
                    class_name=student.class_name,
                    section=student.section,
                    full_name=student.full_name,
                    nationality=student.nationality,
                    place_of_birth=student.place_of_birth,
                    date_of_birth_day=student.date_of_birth_day,
                    date_of_birth_month=student.date_of_birth_month,
                    date_of_birth_year=student.date_of_birth_year,
                    islamic_max=student.islamic_max,
                    islamic_edu_sem1=student.islamic_edu_sem1,
                    islamic_edu_sem2=student.islamic_edu_sem2,
                    islamic_edu_avg=student.islamic_edu_avg,
                    arabic_max=student.arabic_max,
                    arabic_lang_sem1=student.arabic_lang_sem1,
                    arabic_lang_sem2=student.arabic_lang_sem2,
                    arabic_lang_avg=student.arabic_lang_avg,
                    english_max=student.english_max,
                    english_lang_sem1=student.english_lang_sem1,
                    english_lang_sem2=student.english_lang_sem2,
                    english_lang_avg=student.english_lang_avg,
                    math_max=student.math_max,
                    math_sem1=student.math_sem1,
                    math_sem2=student.math_sem2,
                    math_avg=student.math_avg,
                    social_studies_max=student.social_studies_max,
                    social_studies_sem1=student.social_studies_sem1,
                    social_studies_sem2=student.social_studies_sem2,
                    social_studies_avg=student.social_studies_avg,
                    science_max=student.science_max,
                    science_sem1=student.science_sem1,
                    science_sem2=student.science_sem2,
                    science_avg=student.science_avg,
                    art_max=student.art_max,
                    art_sem1=student.art_sem1,
                    art_sem2=student.art_sem2,
                    art_avg=student.art_avg,
                    sports_max=student.sports_max,
                    sports_sem1=student.sports_sem1,
                    sports_sem2=student.sports_sem2,
                    sports_avg=student.sports_avg,
                    craft_max=student.craft_max,
                    craft_sem1=student.craft_sem1,
                    craft_sem2=student.craft_sem2,
                    craft_avg=student.craft_avg,
                    computer_max=student.computer_max,
                    computer_sem1=student.computer_sem1,
                    computer_sem2=student.computer_sem2,
                    computer_avg=student.computer_avg,
                    discipline=student.discipline,
                    absence_days=student.absence_days,
                    total_year_days=student.total_year_days,
                    total=student.total,
                    average=student.average,
                    result=student.result,
                    teacher_sem1=student.teacher_sem1,
                    principal_sem1=student.principal_sem1,
                    sem1_date=student.sem1_date,
                    teacher_sem2=student.teacher_sem2,
                    principal_sem2=student.principal_sem2,
                    sem2_date=student.sem2_date,
                    teacher_notes=student.teacher_notes,
                    repeat_date=student.repeat_date,
                    next_year_start_date=student.next_year_start_date,
                    next_academic_year=student.next_academic_year,
                    finance_max=student.finance_max,
                    finance_sem1=student.finance_sem1,
                    finance_sem2=student.finance_sem2,
                    finance_avg=student.finance_avg
                    )
            else:
                updated_student = None
        if updated_student:
            notifier.data_changed.emit("students")
        return updated_student

    def delete_student_info(self, student_id):
        with self.session_scope() as session:
            student = session.query(StudentInfo).filter(StudentInfo.id == student_id).first()
            if student:
                session.delete(student)
                session.flush()
                deleted = True
            else:
                deleted = False
        if deleted:
            notifier.data_changed.emit("students")
        return deleted

    def get_school(self):
        with self.session_scope() as session:
            school = session.query(School).first()
            if school:
                return School(
                    id=school.id,
                    name=school.name,
                    region=school.region,
                )
            return None

    def create_school(self, name, region):
        with self.session_scope() as session:
            school = School(
                name=name,
                region=region
            )
            session.add(school)
            session.flush()
            notifier.data_changed.emit("schools")
            return school
        

    def edit_school(self, name, region):
        with self.session_scope() as session:
            school = session.query(School).first()
            if school:
                school.name = name
                school.region = region
                session.flush()
                updated_school = School(
                    id=school.id,
                    name=school.name,
                    region=school.region,
                )
                notifier.data_changed.emit("schools")
                return updated_school
            return None

    def delete_school(self, school_id):
        with self.session_scope() as session:
            school = session.query(School).filter(School.id == school_id).first()
            if school:
                session.delete(school)
                session.flush()
                notifier.data_changed.emit("schools")
                return True
            return False

    def close(self):
        """Clean up database connections"""
        try:
            if self.Session:
                self.Session.remove()
            if self.qt_db and self.qt_db.isOpen():
                name = self.qt_db.connectionName()
                self.qt_db.close()
                self.qt_db = None
                QSqlDatabase.removeDatabase(name)
            if self.engine:
                self.engine.dispose()
        except Exception as e:
            print(f"Error during cleanup: {e}")


data_manager = DataManager()



