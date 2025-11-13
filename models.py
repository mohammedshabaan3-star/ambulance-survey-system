# models.py

from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import bcrypt

# سيتم استيراد db من app.py لتجنب التداخل الدائري
# from app import db  ← هذا يُستخدم إذا كان الملف منفصلًا
# لكن في هذا السياق، نفترض أن db مُعرّف مسبقًا في نفس الملف أو تم تمريره

# --- نموذج المستخدم ---
class User(UserMixin):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.String(20), default='user')  # 'admin' أو 'user'

    def set_password(self, password):
        self.password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

    def check_password(self, password):
        return bcrypt.checkpw(password.encode('utf-8'), self.password_hash.encode('utf-8'))

    def __repr__(self):
        return f'<User {self.username}>'

# --- نموذج المحافظات (يُدار من لوحة التحكم) ---
class Governorate:
    __tablename__ = 'governorates'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)

    def __repr__(self):
        return f'<Governorate {self.name}>'

# --- نموذج بلاغ الإسعاف (البيانات الأساسية) ---
class AmbulanceCall:
    __tablename__ = 'ambulance_calls'
    id = db.Column(db.Integer, primary_key=True)
    call_id = db.Column(db.String(50), unique=True, nullable=False, index=True)  # رقم البلاغ
    call_date = db.Column(db.String(20))  # تاريخ البلاغ (نص لدعم التنسيقات المختلفة)
    caller_phone = db.Column(db.String(20))
    governorate_id = db.Column(db.Integer, db.ForeignKey('governorates.id'), nullable=False)
    full_address = db.Column(db.Text)
    employee_name = db.Column(db.String(100))  # سيتم تعبئته تلقائيًا من اسم المستخدم
    call_type = db.Column(db.String(100))
    dispatch_group = db.Column(db.String(100))
    vehicle_code = db.Column(db.String(50))
    call_status = db.Column(db.String(100))
    paramedic_name = db.Column(db.String(100))
    driver_name = db.Column(db.String(100))
    coordination_method = db.Column(db.String(100))

    # العلاقة مع المحافظة
    governorate = db.relationship('Governorate', backref=db.backref('calls', lazy=True))

    def __repr__(self):
        return f'<AmbulanceCall {self.call_id}>'

# --- نموذج السؤال (يدار من لوحة التحكم) ---
class Question:
    __tablename__ = 'questions'
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.Text, nullable=False)
    question_type = db.Column(db.String(20), nullable=False)  # 'rating', 'boolean', 'text'
    options = db.Column(db.Text)  # للاستخدام المستقبلي (يمكن تخزين JSON)
    order_index = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)

    def __repr__(self):
        return f'<Question {self.id}: {self.text[:30]}...>'

# --- نموذج الاستجابة (الاستبيان المُدخل) ---
class Response:
    __tablename__ = 'responses'
    id = db.Column(db.Integer, primary_key=True)
    call_id = db.Column(db.String(50), nullable=False)  # ربط ببلاغ الإسعاف
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # العلاقة مع المستخدم
    user = db.relationship('User', backref=db.backref('responses', lazy=True))

    def __repr__(self):
        return f'<Response {self.id} for call {self.call_id}>'

# --- نموذج الإجابة (رد على سؤال محدد) ---
class Answer:
    __tablename__ = 'answers'
    id = db.Column(db.Integer, primary_key=True)
    response_id = db.Column(db.Integer, db.ForeignKey('responses.id'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('questions.id'), nullable=False)
    answer_value = db.Column(db.Text, nullable=False)

    # علاقات اختيارية (للاستخدام في القوالب)
    response = db.relationship('Response', backref=db.backref('answers', lazy=True))
    question = db.relationship('Question', backref=db.backref('answers', lazy=True))

    def __repr__(self):
        return f'<Answer Q{self.question_id}: {self.answer_value}>'