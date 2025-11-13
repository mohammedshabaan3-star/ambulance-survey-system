import os
from flask import Flask, render_template, redirect, url_for, flash, request, session
from flask_login import LoginManager, login_user, logout_user, login_required, current_user, UserMixin
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from forms import LoginForm, QuestionForm, UserForm, ChangePasswordForm
import bcrypt

app = Flask(__name__)
app.config.from_object('config.Config')
db = SQLAlchemy(app)

# -------------------------
# النماذج
# -------------------------

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.String(20), default='user')
    def set_password(self, password):
        self.password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    def check_password(self, password):
        return bcrypt.checkpw(password.encode('utf-8'), self.password_hash.encode('utf-8'))
    responses = db.relationship('Response', backref='user', lazy=True)

class Governorate(db.Model):
    __tablename__ = 'governorates'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)

class CallType(db.Model):
    __tablename__ = 'call_types'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)

class DispatchGroup(db.Model):
    __tablename__ = 'dispatch_groups'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)

class VehicleCode(db.Model):
    __tablename__ = 'vehicle_codes'
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(50), unique=True, nullable=False)

class CallStatus(db.Model):
    __tablename__ = 'call_statuses'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)

class Paramedic(db.Model):
    __tablename__ = 'paramedics'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)

class Driver(db.Model):
    __tablename__ = 'drivers'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)

class CoordinationMethod(db.Model):
    __tablename__ = 'coordination_methods'
    id = db.Column(db.Integer, primary_key=True)
    method = db.Column(db.String(100), unique=True, nullable=False)

class AmbulanceCall(db.Model):
    __tablename__ = 'ambulance_calls'
    id = db.Column(db.Integer, primary_key=True)
    call_id = db.Column(db.String(50), unique=True, nullable=False, index=True)
    call_date = db.Column(db.Date)
    caller_phone = db.Column(db.String(20))
    governorate_id = db.Column(db.Integer, db.ForeignKey('governorates.id'), nullable=False)
    call_type_id = db.Column(db.Integer, db.ForeignKey('call_types.id'), nullable=False)
    dispatch_group_id = db.Column(db.Integer, db.ForeignKey('dispatch_groups.id'), nullable=False)
    vehicle_code_id = db.Column(db.Integer, db.ForeignKey('vehicle_codes.id'), nullable=False)
    call_status_id = db.Column(db.Integer, db.ForeignKey('call_statuses.id'), nullable=False)
    paramedic_id = db.Column(db.Integer, db.ForeignKey('paramedics.id'), nullable=False)
    driver_id = db.Column(db.Integer, db.ForeignKey('drivers.id'), nullable=False)
    coordination_method_id = db.Column(db.Integer, db.ForeignKey('coordination_methods.id'), nullable=False)
    employee_name = db.Column(db.String(100))
    full_address = db.Column(db.Text)

class Question(db.Model):
    __tablename__ = 'questions'
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.Text, nullable=False)
    question_type = db.Column(db.String(20), nullable=False)
    order_index = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    answers = db.relationship('Answer', backref='question', lazy=True)

class Response(db.Model):
    __tablename__ = 'responses'
    id = db.Column(db.Integer, primary_key=True)
    call_id = db.Column(db.String(50), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    answers = db.relationship('Answer', backref='response', lazy=True)

class Answer(db.Model):
    __tablename__ = 'answers'
    id = db.Column(db.Integer, primary_key=True)
    response_id = db.Column(db.Integer, db.ForeignKey('responses.id'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('questions.id'), nullable=False)
    answer_value = db.Column(db.Text, nullable=False)

# -------------------------
# المصادقة
# -------------------------

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# -------------------------
# المسارات
# -------------------------

@app.route('/')
def index():
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin_stats'))
        else:
            return redirect(url_for('enter_call_data'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            return redirect(url_for('index'))
        flash('اسم المستخدم أو كلمة المرور غير صحيحة', 'danger')
    return render_template('login.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/change_password', methods=['GET', 'POST'])
@login_required
def change_password():
    form = ChangePasswordForm()
    if form.validate_on_submit():
        if current_user.check_password(form.old_password.data):
            current_user.set_password(form.new_password.data)
            db.session.commit()
            flash('تم تغيير كلمة المرور بنجاح', 'success')
            return redirect(url_for('index'))
        else:
            flash('كلمة المرور الحالية غير صحيحة', 'danger')
    return render_template('change_password.html', form=form)

@app.route('/enter_call_data', methods=['GET', 'POST'])
@login_required
def enter_call_data():
    governorates = Governorate.query.all()
    call_types = CallType.query.all()
    dispatch_groups = DispatchGroup.query.all()
    vehicle_codes = VehicleCode.query.all()
    call_statuses = CallStatus.query.all()
    paramedics = Paramedic.query.all()
    drivers = Driver.query.all()
    coordination_methods = CoordinationMethod.query.all()

    if request.method == 'POST':
        call_id = request.form.get('call_id', '').strip()
        if not call_id:
            flash('يرجى إدخال رقم البلاغ', 'warning')
            return render_template('survey/enter_call_data.html', **locals())

        # التحقق من الحالة
        call_status_id = request.form.get('call_status_id')
        selected_status = CallStatus.query.get(call_status_id)
        if not selected_status or selected_status.name != 'تم الرد':
            flash('لا يمكن حفظ بيانات البلاغ إلا إذا كانت الحالة "تم الرد".', 'warning')
            return render_template('survey/enter_call_data.html', **locals())

        call_date_str = request.form.get('call_date')
        call_date = datetime.strptime(call_date_str, '%Y-%m-%d').date() if call_date_str else None

        session['call_data'] = {
            'call_id': call_id,
            'call_date': call_date.isoformat() if call_date else None,
            'caller_phone': request.form.get('caller_phone', '').strip(),
            'governorate_id': request.form.get('governorate_id'),
            'call_type_id': request.form.get('call_type_id'),
            'dispatch_group_id': request.form.get('dispatch_group_id'),
            'vehicle_code_id': request.form.get('vehicle_code_id'),
            'call_status_id': request.form.get('call_status_id'),
            'paramedic_id': request.form.get('paramedic_id'),
            'driver_id': request.form.get('driver_id'),
            'coordination_method_id': request.form.get('coordination_method_id'),
            'employee_name': current_user.username,
            'full_address': request.form.get('full_address', '').strip(),
        }
        return redirect(url_for('fill_survey'))

    return render_template('survey/enter_call_data.html', **locals())

@app.route('/fill_survey', methods=['GET', 'POST'])
@login_required
def fill_survey():
    call_data = session.get('call_data')
    if not call_data:
        return redirect(url_for('enter_call_data'))

    questions = Question.query.filter_by(is_active=True).order_by(Question.order_index).all()
    if not questions:
        flash('لا توجد أسئلة نشطة.', 'warning')
        return redirect(url_for('enter_call_data'))

    governorates = Governorate.query.all()
    governorates_dict = {g.id: g for g in governorates}

    if request.method == 'POST':
        existing_call = AmbulanceCall.query.filter_by(call_id=call_data['call_id']).first()
        if not existing_call:
            from datetime import datetime as dt
            new_call = AmbulanceCall(
                call_id=call_data['call_id'],
                call_date=dt.fromisoformat(call_data['call_date']) if call_data['call_date'] else None,
                caller_phone=call_data['caller_phone'],
                governorate_id=call_data['governorate_id'],
                call_type_id=call_data['call_type_id'],
                dispatch_group_id=call_data['dispatch_group_id'],
                vehicle_code_id=call_data['vehicle_code_id'],
                call_status_id=call_data['call_status_id'],
                paramedic_id=call_data['paramedic_id'],
                driver_id=call_data['driver_id'],
                coordination_method_id=call_data['coordination_method_id'],
                employee_name=call_data['employee_name'],
                full_address=call_data['full_address'],
            )
            db.session.add(new_call)
            db.session.flush()

        response = Response(call_id=call_data['call_id'], user_id=current_user.id)
        db.session.add(response)
        db.session.flush()

        for q in questions:
            ans_val = request.form.get(f'q_{q.id}', '').strip()
            if not ans_val:
                flash(f'الإجابة على سؤال "{q.text[:40]}..." مطلوبة.', 'warning')
                return render_template('survey/fill_survey.html', questions=questions, governorates_dict=governorates_dict)

            if q.question_type == 'rating' and ans_val not in {'1', '2', '3', '4', '5'}:
                flash(f'التقييم يجب أن يكون من 1 إلى 5.', 'danger')
                return render_template('survey/fill_survey.html', questions=questions, governorates_dict=governorates_dict)

            if q.question_type == 'boolean' and ans_val not in {'نعم', 'لا', 'لا يعلم'}:
                flash(f'الإجابة يجب أن تكون "نعم"، "لا"، أو "لا يعلم".', 'danger')
                return render_template('survey/fill_survey.html', questions=questions, governorates_dict=governorates_dict)

            answer = Answer(response_id=response.id, question_id=q.id, answer_value=ans_val)
            db.session.add(answer)

        db.session.commit()
        session.pop('call_data', None)
        flash('تم حفظ الاستبيان بنجاح!', 'success')
        return redirect(url_for('enter_call_data'))

    return render_template('survey/fill_survey.html', questions=questions, governorates_dict=governorates_dict)

@app.route('/my_responses')
@login_required
def my_responses():
    responses = Response.query.filter_by(user_id=current_user.id).order_by(Response.created_at.desc()).all()
    return render_template('survey/my_responses.html', responses=responses)

@app.route('/response/<int:id>')
@login_required
def view_response(id):
    response = Response.query.get_or_404(id)
    if response.user_id != current_user.id and current_user.role != 'admin':
        flash('ليس لديك صلاحية لعرض هذا الاستبيان.', 'danger')
        return redirect(url_for('my_responses'))
    answers = Answer.query.filter_by(response_id=id).all()
    questions = {q.id: q for q in Question.query.all()}
    call = AmbulanceCall.query.filter_by(call_id=response.call_id).first()
    return render_template('survey/view_response.html', response=response, answers=answers, questions=questions, call=call)

# -------------------------
# لوحة التحكم (Admin)
# -------------------------

@app.route('/admin/questions', methods=['GET', 'POST'])
@login_required
def admin_questions():
    if current_user.role != 'admin': return redirect(url_for('index'))
    form = QuestionForm()
    if form.validate_on_submit():
        q = Question(
            text=form.text.data,
            question_type=form.question_type.data,
            order_index=form.order_index.data,
            is_active=form.is_active.data
        )
        db.session.add(q)
        db.session.commit()
        flash('تمت إضافة السؤال.', 'success')
        return redirect(url_for('admin_questions'))
    questions = Question.query.order_by(Question.order_index).all()
    return render_template('admin/questions.html', form=form, questions=questions)

@app.route('/admin/questions/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_question(id):
    if current_user.role != 'admin':
        return redirect(url_for('index'))
    question = Question.query.get_or_404(id)
    form = QuestionForm(obj=question)
    if form.validate_on_submit():
        question.text = form.text.data
        question.question_type = form.question_type.data
        question.order_index = form.order_index.data
        question.is_active = form.is_active.data
        db.session.commit()
        flash('تم تحديث السؤال بنجاح', 'success')
        return redirect(url_for('admin_questions'))
    questions = Question.query.order_by(Question.order_index).all()
    return render_template('admin/questions.html', form=form, questions=questions, edit_id=id)

@app.route('/admin/questions/toggle/<int:id>', methods=['POST'])
@login_required
def toggle_question(id):
    if current_user.role != 'admin': return redirect(url_for('index'))
    q = Question.query.get_or_404(id)
    q.is_active = not q.is_active
    db.session.commit()
    flash(f'تم {"\u062a\u0641\u0639\u064a\u0644" if q.is_active else "\u062a\u0639\u0637\u064a\u0644"} السؤال', 'success')
    return redirect(url_for('admin_questions'))

@app.route('/admin/questions/delete/<int:id>', methods=['POST', 'GET'])
@login_required
def delete_question(id):
    if current_user.role != 'admin':
        return redirect(url_for('index'))
    q = Question.query.get_or_404(id)
    try:
        db.session.delete(q)
        db.session.commit()
        flash('تم حذف السؤال بنجاح', 'success')
    except Exception as e:
        db.session.rollback()
        flash('فشل الحذف. قد يكون السؤال مستخدم في استجابات موجودة', 'danger')
    return redirect(url_for('admin_questions'))

@app.route('/admin/users', methods=['GET', 'POST'])
@login_required
def admin_users():
    if current_user.role != 'admin': return redirect(url_for('index'))
    form = UserForm()
    if form.validate_on_submit():
        if User.query.filter_by(username=form.username.data).first():
            flash('اسم المستخدم موجود مسبقًا.', 'danger')
        else:
            u = User(username=form.username.data, role=form.role.data)
            u.set_password('123456')
            db.session.add(u)
            db.session.commit()
            flash(f'تم إنشاء المستخدم {u.username}.', 'success')
            return redirect(url_for('admin_users'))
    users = User.query.all()
    return render_template('admin/users.html', form=form, users=users)

@app.route('/admin/users/reset_password/<int:id>', methods=['POST'])
@login_required
def reset_password(id):
    if current_user.role != 'admin': return redirect(url_for('index'))
    u = User.query.get_or_404(id)
    u.set_password('123456')
    db.session.commit()
    flash(f'تمت إعادة تعيين كلمة مرور {u.username} إلى 123456', 'success')
    return redirect(url_for('admin_users'))

@app.route('/admin/users/delete/<int:id>', methods=['POST'])
@login_required
def delete_user(id):
    if current_user.role != 'admin': return redirect(url_for('index'))
    u = User.query.get_or_404(id)
    if u.username == 'admin':
        flash('لا يمكن حذف مستخدم admin الرئيسي', 'danger')
        return redirect(url_for('admin_users'))
    db.session.delete(u)
    db.session.commit()
    flash(f'تم حذف المستخدم {u.username}', 'success')
    return redirect(url_for('admin_users'))

@app.route('/admin/stats', methods=['GET', 'POST'])
@login_required
def admin_stats():
    if current_user.role != 'admin': return redirect(url_for('index'))
    
    # الفلاتر المتقدمة
    filters = {
        'governorate_id': request.form.get('governorate_id'),
        'call_status_id': request.form.get('call_status_id'),
        'user_id': request.form.get('user_id'),
        'call_type_id': request.form.get('call_type_id'),
        'driver_id': request.form.get('driver_id'),
        'paramedic_id': request.form.get('paramedic_id'),
        'vehicle_code_id': request.form.get('vehicle_code_id'),
        'start_date': request.form.get('start_date'),
        'end_date': request.form.get('end_date'),
    }

    # بناء الاستعلام الأساسي
    query = db.session.query(Response, AmbulanceCall, User, CallStatus, Governorate, Driver, Paramedic, VehicleCode)\
        .join(AmbulanceCall, Response.call_id == AmbulanceCall.call_id)\
        .join(User, Response.user_id == User.id)\
        .join(CallStatus, AmbulanceCall.call_status_id == CallStatus.id)\
        .join(Governorate, AmbulanceCall.governorate_id == Governorate.id)\
        .join(Driver, AmbulanceCall.driver_id == Driver.id)\
        .join(Paramedic, AmbulanceCall.paramedic_id == Paramedic.id)\
        .join(VehicleCode, AmbulanceCall.vehicle_code_id == VehicleCode.id)

    # تطبيق الفلاتر
    if filters['governorate_id']:
        query = query.filter(AmbulanceCall.governorate_id == filters['governorate_id'])
    if filters['call_status_id']:
        query = query.filter(AmbulanceCall.call_status_id == filters['call_status_id'])
    if filters['user_id']:
        query = query.filter(Response.user_id == filters['user_id'])
    if filters['call_type_id']:
        query = query.filter(AmbulanceCall.call_type_id == filters['call_type_id'])
    if filters['driver_id']:
        query = query.filter(AmbulanceCall.driver_id == filters['driver_id'])
    if filters['paramedic_id']:
        query = query.filter(AmbulanceCall.paramedic_id == filters['paramedic_id'])
    if filters['vehicle_code_id']:
        query = query.filter(AmbulanceCall.vehicle_code_id == filters['vehicle_code_id'])
    if filters['start_date']:
        query = query.filter(Response.created_at >= filters['start_date'])
    if filters['end_date']:
        query = query.filter(Response.created_at <= filters['end_date'])

    results = query.all()
    total = len(results)

    # حساب تقييمات السائقين
    driver_ratings = {}
    driver_counts = {}
    for r, call, user, status, gov, driver, paramedic, vehicle in results:
        answers = Answer.query.filter_by(response_id=r.id).all()
        for a in answers:
            q = Question.query.get(a.question_id)
            if q and q.question_type == 'rating' and a.answer_value.isdigit():
                rating = int(a.answer_value)
                # تحديد إذا كان السؤال متعلق بالسائق (يمكن تخصيص هذا حسب نص السؤال)
                if 'سائق' in q.text or 'قيادة' in q.text or 'سلوك' in q.text:
                    if driver.name not in driver_ratings:
                        driver_ratings[driver.name] = 0
                        driver_counts[driver.name] = 0
                    driver_ratings[driver.name] += rating
                    driver_counts[driver.name] += 1
    
    # حساب المتوسطات للسائقين
    for driver_name in driver_ratings:
        if driver_counts[driver_name] > 0:
            driver_ratings[driver_name] = driver_ratings[driver_name] / driver_counts[driver_name]

    # حساب تقييمات المسعفين
    paramedic_ratings = {}
    paramedic_counts = {}
    for r, call, user, status, gov, driver, paramedic, vehicle in results:
        answers = Answer.query.filter_by(response_id=r.id).all()
        for a in answers:
            q = Question.query.get(a.question_id)
            if q and q.question_type == 'rating' and a.answer_value.isdigit():
                rating = int(a.answer_value)
                # تحديد إذا كان السؤال متعلق بالمسعف
                if 'مسعف' in q.text or 'طبي' in q.text or 'علاج' in q.text or 'تعامل' in q.text:
                    if paramedic.name not in paramedic_ratings:
                        paramedic_ratings[paramedic.name] = 0
                        paramedic_counts[paramedic.name] = 0
                    paramedic_ratings[paramedic.name] += rating
                    paramedic_counts[paramedic.name] += 1
    
    # حساب المتوسطات للمسعفين
    for paramedic_name in paramedic_ratings:
        if paramedic_counts[paramedic_name] > 0:
            paramedic_ratings[paramedic_name] = paramedic_ratings[paramedic_name] / paramedic_counts[paramedic_name]

    # حساب تقييمات السيارات
    vehicle_ratings = {}
    vehicle_counts = {}
    for r, call, user, status, gov, driver, paramedic, vehicle in results:
        answers = Answer.query.filter_by(response_id=r.id).all()
        for a in answers:
            q = Question.query.get(a.question_id)
            if q and q.question_type == 'rating' and a.answer_value.isdigit():
                rating = int(a.answer_value)
                # تحديد إذا كان السؤال متعلق بالسيارة
                if 'سيارة' in q.text or 'نظافة' in q.text or 'معدات' in q.text:
                    if vehicle.code not in vehicle_ratings:
                        vehicle_ratings[vehicle.code] = 0
                        vehicle_counts[vehicle.code] = 0
                    vehicle_ratings[vehicle.code] += rating
                    vehicle_counts[vehicle.code] += 1
    
    # حساب المتوسطات للسيارات
    for vehicle_code in vehicle_ratings:
        if vehicle_counts[vehicle_code] > 0:
            vehicle_ratings[vehicle_code] = vehicle_ratings[vehicle_code] / vehicle_counts[vehicle_code]

    # حساب أداء المحافظات
    governorate_performance = {}
    for r, call, user, status, gov, driver, paramedic, vehicle in results:
        if gov.name not in governorate_performance:
            governorate_performance[gov.name] = {'count': 0, 'rating_sum': 0, 'rating_count': 0}
        governorate_performance[gov.name]['count'] += 1
        
        # حساب متوسط الرضا للمحافظة
        answers = Answer.query.filter_by(response_id=r.id).all()
        for a in answers:
            q = Question.query.get(a.question_id)
            if q and q.question_type == 'rating' and a.answer_value.isdigit():
                rating = int(a.answer_value)
                governorate_performance[gov.name]['rating_sum'] += rating
                governorate_performance[gov.name]['rating_count'] += 1
    
    # حساب المتوسطات للمحافظات
    for gov_name in governorate_performance:
        if governorate_performance[gov_name]['rating_count'] > 0:
            governorate_performance[gov_name]['avg_rating'] = governorate_performance[gov_name]['rating_sum'] / governorate_performance[gov_name]['rating_count']
        else:
            governorate_performance[gov_name]['avg_rating'] = 0

    # إحصائيات الملخص
    summary_stats = {
        'total_drivers': len(set(d.name for _, _, _, _, _, d, _, _ in results)),
        'total_paramedics': len(set(p.name for _, _, _, _, _, _, p, _ in results)),
        'total_vehicles': len(set(v.code for _, _, _, _, _, _, _, v in results)),
        'total_governorates': len(set(g.name for _, _, _, _, g, _, _, _ in results)),
        'best_driver_rating': max(driver_ratings.values()) if driver_ratings else 0,
        'best_paramedic_rating': max(paramedic_ratings.values()) if paramedic_ratings else 0,
        'best_vehicle_rating': max(vehicle_ratings.values()) if vehicle_ratings else 0,
        'avg_satisfaction': sum(gp['avg_rating'] for gp in governorate_performance.values()) / len(governorate_performance) if governorate_performance else 0
    }

    # أحدث التغذية الراجعة النصية
    recent_feedback = []
    for r, call, user, status, gov, driver, paramedic, vehicle in results[-20:]:
        answers = Answer.query.filter_by(response_id=r.id).all()
        for a in answers:
            q = Question.query.get(a.question_id)
            if q and q.question_type == 'text' and a.answer_value.strip():
                recent_feedback.append({
                    'question_text': q.text,
                    'answer_value': a.answer_value,
                    'call_id': r.call_id,
                    'created_at': r.created_at
                })
    
    recent_feedback = sorted(recent_feedback, key=lambda x: x['created_at'], reverse=True)

    # جلب الكائنات للعرض
    governorates = Governorate.query.all()
    call_statuses = CallStatus.query.all()
    users = User.query.all()
    call_types = CallType.query.all()
    drivers = Driver.query.all()
    paramedics = Paramedic.query.all()
    vehicle_codes = VehicleCode.query.all()

    return render_template('admin/stats.html',
        total=total,
        governorates=governorates,
        call_statuses=call_statuses,
        users=users,
        call_types=call_types,
        drivers=drivers,
        paramedics=paramedics,
        vehicle_codes=vehicle_codes,
        filters=filters,
        driver_ratings=driver_ratings,
        paramedic_ratings=paramedic_ratings,
        vehicle_ratings=vehicle_ratings,
        governorate_performance=governorate_performance,
        summary_stats=summary_stats,
        recent_feedback=recent_feedback
    )

@app.route('/admin/export_excel', methods=['POST'])
@login_required
def export_excel():
    if current_user.role != 'admin': return redirect(url_for('index'))
    
    try:
        import openpyxl
        from openpyxl.styles import Font, Alignment
        from io import BytesIO
        from flask import send_file
    except ImportError:
        flash('مكتبة openpyxl غير مثبتة. قم بتثبيتها أولاً.', 'danger')
        return redirect(url_for('admin_stats'))
    
    filters = {
        'governorate_id': request.form.get('governorate_id'),
        'call_status_id': request.form.get('call_status_id'),
        'user_id': request.form.get('user_id'),
        'call_type_id': request.form.get('call_type_id'),
        'driver_id': request.form.get('driver_id'),
        'paramedic_id': request.form.get('paramedic_id'),
        'vehicle_code_id': request.form.get('vehicle_code_id'),
        'start_date': request.form.get('start_date'),
        'end_date': request.form.get('end_date'),
    }

    query = db.session.query(Response, AmbulanceCall, User, CallStatus, Governorate, CallType, Driver, Paramedic, VehicleCode)\
        .join(AmbulanceCall, Response.call_id == AmbulanceCall.call_id)\
        .join(User, Response.user_id == User.id)\
        .join(CallStatus, AmbulanceCall.call_status_id == CallStatus.id)\
        .join(Governorate, AmbulanceCall.governorate_id == Governorate.id)\
        .join(CallType, AmbulanceCall.call_type_id == CallType.id)\
        .join(Driver, AmbulanceCall.driver_id == Driver.id)\
        .join(Paramedic, AmbulanceCall.paramedic_id == Paramedic.id)\
        .join(VehicleCode, AmbulanceCall.vehicle_code_id == VehicleCode.id)

    if filters['governorate_id']:
        query = query.filter(AmbulanceCall.governorate_id == filters['governorate_id'])
    if filters['call_status_id']:
        query = query.filter(AmbulanceCall.call_status_id == filters['call_status_id'])
    if filters['user_id']:
        query = query.filter(Response.user_id == filters['user_id'])
    if filters['call_type_id']:
        query = query.filter(AmbulanceCall.call_type_id == filters['call_type_id'])
    if filters['driver_id']:
        query = query.filter(AmbulanceCall.driver_id == filters['driver_id'])
    if filters['paramedic_id']:
        query = query.filter(AmbulanceCall.paramedic_id == filters['paramedic_id'])
    if filters['vehicle_code_id']:
        query = query.filter(AmbulanceCall.vehicle_code_id == filters['vehicle_code_id'])
    if filters['start_date']:
        query = query.filter(Response.created_at >= filters['start_date'])
    if filters['end_date']:
        query = query.filter(Response.created_at <= filters['end_date'])

    results = query.all()
    
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'الاستبيانات المتقدمة'
    
    headers = ['رقم البلاغ', 'تاريخ البلاغ', 'المحافظة', 'نوع البلاغ', 'حالة المكالمة', 'السائق', 'المسعف', 'كود السيارة', 'المستخدم', 'تاريخ الاستبيان']
    questions = Question.query.filter_by(is_active=True).order_by(Question.order_index).all()
    for q in questions:
        headers.append(q.text[:50])
    
    for col, header in enumerate(headers, 1):
        cell = ws.cell(1, col, header)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal='center')
    
    for row_idx, (resp, call, user, status, gov, call_type, driver, paramedic, vehicle) in enumerate(results, 2):
        ws.cell(row_idx, 1, call.call_id)
        ws.cell(row_idx, 2, str(call.call_date) if call.call_date else '')
        ws.cell(row_idx, 3, gov.name)
        ws.cell(row_idx, 4, call_type.name)
        ws.cell(row_idx, 5, status.name)
        ws.cell(row_idx, 6, driver.name)
        ws.cell(row_idx, 7, paramedic.name)
        ws.cell(row_idx, 8, vehicle.code)
        ws.cell(row_idx, 9, user.username)
        ws.cell(row_idx, 10, resp.created_at.strftime('%Y-%m-%d %H:%M'))
        
        answers = Answer.query.filter_by(response_id=resp.id).all()
        answer_dict = {a.question_id: a.answer_value for a in answers}
        
        for col_idx, q in enumerate(questions, 11):
            ws.cell(row_idx, col_idx, answer_dict.get(q.id, ''))
    
    output = BytesIO()
    wb.save(output)
    output.seek(0)
    
    return send_file(output, download_name='تقرير_الإسعاف_المتقدم.xlsx', as_attachment=True, mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

@app.route('/admin/all_responses')
@login_required
def admin_all_responses():
    if current_user.role != 'admin': return redirect(url_for('index'))
    responses = Response.query.order_by(Response.created_at.desc()).all()
    return render_template('admin/all_responses.html', responses=responses)

@app.route('/admin/calls')
@login_required
def admin_calls():
    if current_user.role != 'admin': return redirect(url_for('index'))
    calls = AmbulanceCall.query.order_by(AmbulanceCall.call_date.desc()).all()
    return render_template('admin/calls.html', calls=calls)

@app.route('/admin/calls/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_call(id):
    if current_user.role != 'admin': return redirect(url_for('index'))
    call = AmbulanceCall.query.get_or_404(id)
    
    if request.method == 'POST':
        call.call_status_id = request.form.get('call_status_id')
        call.governorate_id = request.form.get('governorate_id')
        call.call_type_id = request.form.get('call_type_id')
        call.dispatch_group_id = request.form.get('dispatch_group_id')
        call.vehicle_code_id = request.form.get('vehicle_code_id')
        call.paramedic_id = request.form.get('paramedic_id')
        call.driver_id = request.form.get('driver_id')
        call.coordination_method_id = request.form.get('coordination_method_id')
        call.full_address = request.form.get('full_address', '').strip()
        call.caller_phone = request.form.get('caller_phone', '').strip()
        
        call_date_str = request.form.get('call_date')
        if call_date_str:
            call.call_date = datetime.strptime(call_date_str, '%Y-%m-%d').date()
        
        db.session.commit()
        flash('تم تحديث البلاغ بنجاح', 'success')
        return redirect(url_for('admin_calls'))
    
    governorates = Governorate.query.all()
    call_types = CallType.query.all()
    dispatch_groups = DispatchGroup.query.all()
    vehicle_codes = VehicleCode.query.all()
    call_statuses = CallStatus.query.all()
    paramedics = Paramedic.query.all()
    drivers = Driver.query.all()
    coordination_methods = CoordinationMethod.query.all()
    
    return render_template('admin/edit_call.html', 
                         call=call,
                         governorates=governorates,
                         call_types=call_types,
                         dispatch_groups=dispatch_groups,
                         vehicle_codes=vehicle_codes,
                         call_statuses=call_statuses,
                         paramedics=paramedics,
                         drivers=drivers,
                         coordination_methods=coordination_methods)

# -------------------------
# إدارة القوائم
# -------------------------

MODELS = {
    'governorates': Governorate,
    'call_types': CallType,
    'dispatch_groups': DispatchGroup,
    'vehicle_codes': VehicleCode,
    'call_statuses': CallStatus,
    'paramedics': Paramedic,
    'drivers': Driver,
    'coordination_methods': CoordinationMethod,
}

DISPLAY_NAMES = {
    'governorates': 'المحافظات',
    'call_types': 'أنواع البلاغ',
    'dispatch_groups': 'مجموعات الإرسال',
    'vehicle_codes': 'أكواد السيارات',
    'call_statuses': 'حالات المكالمة',
    'paramedics': 'أسماء المسعفين',
    'drivers': 'أسماء السائقين',
    'coordination_methods': 'كيف تم التنسيق',
}

@app.route('/admin/<table>', methods=['GET', 'POST'])
@login_required
def admin_list_manager(table):
    if current_user.role != 'admin': return redirect(url_for('index'))
    model = MODELS.get(table)
    if not model:
        return "Invalid table", 404

    field = 'code' if table == 'vehicle_codes' else ('method' if table == 'coordination_methods' else 'name')
    if request.method == 'POST':
        value = request.form.get(field).strip()
        if value and not model.query.filter(getattr(model, field) == value).first():
            obj = model(**{field: value})
            db.session.add(obj)
            db.session.commit()
            flash(f'تمت الإضافة: {value}', 'success')
        else:
            flash('القيمة موجودة مسبقًا أو فارغة.', 'warning')
    items = model.query.all()
    return render_template('admin/list_manager.html', title=DISPLAY_NAMES.get(table, table), items=items, field=field, table=table)

@app.route('/admin/<table>/delete/<int:id>', methods=['POST', 'GET'])
@login_required
def delete_item(table, id):
    if current_user.role != 'admin': return redirect(url_for('index'))
    model = MODELS.get(table)
    if not model:
        return "Invalid table", 404
    item = model.query.get_or_404(id)
    try:
        db.session.delete(item)
        db.session.commit()
        flash('تم الحذف بنجاح.', 'success')
    except Exception as e:
        db.session.rollback()
        flash('فشل الحذف. قد يكون العنصر مستخدم في سجلات أخرى.', 'danger')
    return redirect(url_for('admin_list_manager', table=table))

@app.route('/admin/<table>/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_item(table, id):
    if current_user.role != 'admin': return redirect(url_for('index'))
    model = MODELS.get(table)
    if not model:
        return "Invalid table", 404
    
    item = model.query.get_or_404(id)
    field = 'code' if table == 'vehicle_codes' else ('method' if table == 'coordination_methods' else 'name')
    
    if request.method == 'POST':
        value = request.form.get(field, '').strip()
        if value:
            setattr(item, field, value)
            db.session.commit()
            flash('تم التحديث بنجاح', 'success')
            return redirect(url_for('admin_list_manager', table=table))
        else:
            flash('القيمة لا يمكن أن تكون فارغة', 'warning')
    
    items = model.query.all()
    return render_template('admin/list_manager.html', 
                         title=DISPLAY_NAMES.get(table, table), 
                         items=items, 
                         field=field, 
                         table=table,
                         edit_item=item)

# -------------------------
# تهيئة أولية
# -------------------------

with app.app_context():
    db.create_all()
    if not User.query.filter_by(username='admin').first():
        admin = User(username='admin', role='admin')
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)