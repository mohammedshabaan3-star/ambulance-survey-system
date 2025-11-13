from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SelectField, TextAreaField, BooleanField, SubmitField, IntegerField
from wtforms.validators import DataRequired, Length, EqualTo

class LoginForm(FlaskForm):
    username = StringField('اسم المستخدم', validators=[DataRequired()])
    password = PasswordField('كلمة المرور', validators=[DataRequired()])
    submit = SubmitField('دخول')

class QuestionForm(FlaskForm):
    text = TextAreaField('نص السؤال', validators=[DataRequired()])
    question_type = SelectField('نوع السؤال', choices=[
        ('rating', 'تقييم (1-5)'),
        ('boolean', 'نعم/لا/لا يعلم'),
        ('text', 'نص حر')
    ], validators=[DataRequired()])
    order_index = IntegerField('الترتيب', default=0)
    is_active = BooleanField('نشط', default=True)
    submit = SubmitField('حفظ')

class UserForm(FlaskForm):
    username = StringField('اسم المستخدم', validators=[DataRequired(), Length(min=3)])
    role = SelectField('الصلاحية', choices=[('user', 'مستخدم'), ('admin', 'مسؤول')], default='user')
    submit = SubmitField('إنشاء')

class ChangePasswordForm(FlaskForm):
    old_password = PasswordField('كلمة المرور الحالية', validators=[DataRequired()])
    new_password = PasswordField('كلمة المرور الجديدة', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('تأكيد كلمة المرور', validators=[DataRequired(), EqualTo('new_password', message='كلمتا المرور غير متطابقتين')])
    submit = SubmitField('تغيير كلمة المرور')