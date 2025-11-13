"""
سكريبت لتهيئة البيانات الأساسية للنظام
"""
from app import app, db
from app import Governorate, CallType, DispatchGroup, VehicleCode, CallStatus, Paramedic, Driver, CoordinationMethod, User, Question

def init_basic_data():
    with app.app_context():
        # إنشاء الجداول
        db.create_all()
        
        # إضافة المسؤول الرئيسي
        if not User.query.filter_by(username='admin').first():
            admin = User(username='admin', role='admin')
            admin.set_password('admin123')
            db.session.add(admin)
            print("✓ تم إنشاء مستخدم admin")
        
        # إضافة حالات المكالمة الأساسية
        if CallStatus.query.count() == 0:
            statuses = ['تم الرد', 'لم يتم الرد', 'مشغول', 'ملغي']
            for status in statuses:
                db.session.add(CallStatus(name=status))
            print("✓ تم إضافة حالات المكالمة")
        
        # إضافة محافظات مصر
        if Governorate.query.count() == 0:
            governorates = [
                'القاهرة', 'الجيزة', 'الإسكندرية', 'الدقهلية', 'البحيرة', 'الفيوم',
                'الغربية', 'الإسماعيلية', 'المنوفية', 'المنيا', 'القليوبية', 'الوادي الجديد',
                'الشرقية', 'أسيوط', 'سوهاج', 'قنا', 'أسوان', 'الأقصر',
                'البحر الأحمر', 'كفر الشيخ', 'مطروح', 'الأقصر', 'قنا', 'بني سويف',
                'بورسعيد', 'دمياط', 'الأقصر', 'جنوب سيناء', 'شمال سيناء'
            ]
            for gov in set(governorates):
                db.session.add(Governorate(name=gov))
            print("✓ تم إضافة المحافظات")
        
        # إضافة أنواع البلاغات الأساسية
        if CallType.query.count() == 0:
            call_types = ['حادث مروري', 'حالة طبية طارئة', 'حريق', 'إصابة عمل', 'أخرى']
            for ct in call_types:
                db.session.add(CallType(name=ct))
            print("✓ تم إضافة أنواع البلاغات")
        
        # إضافة مجموعات الإرسال الأساسية
        if DispatchGroup.query.count() == 0:
            groups = ['المجموعة الأولى', 'المجموعة الثانية', 'المجموعة الثالثة']
            for g in groups:
                db.session.add(DispatchGroup(name=g))
            print("✓ تم إضافة مجموعات الإرسال")
        
        # إضافة أكواد السيارات الأساسية
        if VehicleCode.query.count() == 0:
            codes = ['AMB-001', 'AMB-002', 'AMB-003', 'AMB-004', 'AMB-005']
            for code in codes:
                db.session.add(VehicleCode(code=code))
            print("✓ تم إضافة أكواد السيارات")
        
        # إضافة مسعفين وسائقين أساسيين
        if Paramedic.query.count() == 0:
            paramedics = ['أحمد محمد', 'محمد علي', 'علي حسن', 'حسن إبراهيم']
            for p in paramedics:
                db.session.add(Paramedic(name=p))
            print("✓ تم إضافة المسعفين")
        
        if Driver.query.count() == 0:
            drivers = ['خالد أحمد', 'سعيد محمد', 'عمر علي', 'يوسف حسن']
            for d in drivers:
                db.session.add(Driver(name=d))
            print("✓ تم إضافة السائقين")
        
        # إضافة طرق التنسيق
        if CoordinationMethod.query.count() == 0:
            methods = ['هاتف', 'راديو', 'تطبيق', 'مباشر']
            for m in methods:
                db.session.add(CoordinationMethod(method=m))
            print("✓ تم إضافة طرق التنسيق")
        
        # إضافة أسئلة استبيان أساسية
        if Question.query.count() == 0:
            questions = [
                ('ما مدى رضاك عن سرعة الاستجابة؟', 'rating', 1),
                ('هل كان الطاقم الطبي محترفاً؟', 'boolean', 2),
                ('ما مدى رضاك عن جودة الخدمة المقدمة؟', 'rating', 3),
                ('هل كانت المعدات الطبية متوفرة وجاهزة؟', 'boolean', 4),
                ('ملاحظات إضافية', 'text', 5),
            ]
            for text, qtype, order in questions:
                db.session.add(Question(text=text, question_type=qtype, order_index=order, is_active=True))
            print("✓ تم إضافة الأسئلة الأساسية")
        
        db.session.commit()
        print("\n✅ تم تهيئة النظام بنجاح!")
        print("معلومات تسجيل الدخول:")
        print("اسم المستخدم: admin")
        print("كلمة المرور: admin123")

if __name__ == '__main__':
    init_basic_data()
