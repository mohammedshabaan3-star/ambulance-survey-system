from app import app, db, User

with app.app_context():
    # Check if admin user exists
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(username='admin', role='admin')
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        print("Admin user created: username=admin, password=admin123")
    else:
        print("Admin user already exists")
    
    # Check if test user exists
    test_user = User.query.filter_by(username='user1').first()
    if not test_user:
        test_user = User(username='user1', role='user')
        test_user.set_password('user123')
        db.session.add(test_user)
        db.session.commit()
        print("Test user created: username=user1, password=user123")
    else:
        print("Test user already exists")