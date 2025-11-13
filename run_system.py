#!/usr/bin/env python3
"""
نظام استبيان الإسعاف المتقدم
تشغيل سريع للنظام مع النظام الإحصائي المتطور
"""

import os
import sys
from app import app, db
from models import *

def create_sample_data():
    """إنشاء بيانات تجريبية للاختبار"""
    with app.app_context():
        # إنشاء الجداول
        db.create_all()
        
        # إنشاء مستخدم admin إذا لم يكن موجوداً
        if not User.query.filter_by(username='admin').first():
            admin = User(username='admin', role='admin')
            admin.set_password('admin123')
            db.session.add(admin)
        
        # إنشاء بيانات أساسية إذا لم تكن موجودة
        if not Governorate.query.first():
            # المحافظات
            govs = ['الرياض', 'جدة', 'الدمام', 'مكة المكرمة', 'المدينة المنورة']
            for gov in govs:
                if not Governorate.query.filter_by(name=gov).first():
                    db.session.add(Governorate(name=gov))
            
            # أنواع البلاغات
            call_types = ['حادث مرور', 'حالة طبية طارئة', 'حريق', 'غرق', 'سقوط']
            for ct in call_types:
                if not CallType.query.filter_by(name=ct).first():
                    db.session.add(CallType(name=ct))
            
            # حالات المكالمة
            statuses = ['تم الرد', 'لم يتم الرد', 'مشغول', 'ملغي']
            for status in statuses:
                if not CallStatus.query.filter_by(name=status).first():
                    db.session.add(CallStatus(name=status))
            
            # السائقين
            drivers = ['أحمد محمد', 'سعد العتيبي', 'فهد الشمري', 'عبدالله القحطاني', 'محمد الغامدي']
            for driver in drivers:
                if not Driver.query.filter_by(name=driver).first():
                    db.session.add(Driver(name=driver))
            
            # المسعفين
            paramedics = ['د. خالد أحمد', 'أ. سارة محمد', 'أ. عبدالرحمن علي', 'أ. فاطمة الزهراني', 'أ. يوسف الحربي']
            for paramedic in paramedics:
                if not Paramedic.query.filter_by(name=paramedic).first():
                    db.session.add(Paramedic(name=paramedic))
            
            # أكواد السيارات
            vehicles = ['AMB001', 'AMB002', 'AMB003', 'AMB004', 'AMB005']
            for vehicle in vehicles:
                if not VehicleCode.query.filter_by(code=vehicle).first():
                    db.session.add(VehicleCode(code=vehicle))
            
            # مجموعات الإرسال
            dispatch_groups = ['المجموعة الأولى', 'المجموعة الثانية', 'المجموعة الثالثة']
            for dg in dispatch_groups:
                if not DispatchGroup.query.filter_by(name=dg).first():
                    db.session.add(DispatchGroup(name=dg))
            
            # طرق التنسيق
            coord_methods = ['هاتف', 'راديو', 'تطبيق جوال', 'مباشر']
            for cm in coord_methods:
                if not CoordinationMethod.query.filter_by(method=cm).first():
                    db.session.add(CoordinationMethod(method=cm))
        
        # إنشاء أسئلة تجريبية
        if not Question.query.first():
            questions = [
                {'text': 'كيف تقيم سلوك السائق أثناء القيادة؟', 'type': 'rating', 'order': 1},
                {'text': 'كيف تقيم تعامل المسعف معك؟', 'type': 'rating', 'order': 2},
                {'text': 'كيف تقيم نظافة السيارة والمعدات؟', 'type': 'rating', 'order': 3},
                {'text': 'هل وصل الإسعاف في الوقت المناسب؟', 'type': 'boolean', 'order': 4},
                {'text': 'هل كان المسعف مؤهلاً للتعامل مع الحالة؟', 'type': 'boolean', 'order': 5},
                {'text': 'ملاحظات إضافية أو اقتراحات للتحسين', 'type': 'text', 'order': 6}
            ]
            
            for q in questions:
                if not Question.query.filter_by(text=q['text']).first():
                    question = Question(
                        text=q['text'],
                        question_type=q['type'],
                        order_index=q['order'],
                        is_active=True
                    )
                    db.session.add(question)
        
        db.session.commit()
        print("✅ تم إنشاء البيانات الأساسية بنجاح")

def main():
    """تشغيل النظام"""
    print("🚑 نظام استبيان الإسعاف المتقدم")
    print("=" * 50)
    
    # إنشاء البيانات الأساسية
    create_sample_data()
    
    print("\n📊 النظام الإحصائي المتقدم يتضمن:")
    print("• تقييم أداء السائقين والمسعفين")
    print("• تحليل أداء السيارات والمحافظات")
    print("• رسوم بيانية تفاعلية")
    print("• لوحة تحكم ذكية")
    print("• تصدير التقارير إلى Excel")
    
    print("\n🔐 معلومات تسجيل الدخول:")
    print("المسؤول: admin / admin123")
    
    print("\n🌐 سيتم تشغيل النظام على:")
    print("http://localhost:5000")
    print("\n" + "=" * 50)
    
    # تشغيل التطبيق
    app.run(debug=True, host='0.0.0.0', port=5000)

if __name__ == '__main__':
    main()