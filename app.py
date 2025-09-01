import os
import logging
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from sqlalchemy.orm import DeclarativeBase
from werkzeug.middleware.proxy_fix import ProxyFix

# Configure logging
logging.basicConfig(level=logging.DEBUG)

class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)
login_manager = LoginManager()

# Create the app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "pulse-app-secret-key-2024")
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

# Configure the database
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "postgresql://neondb_owner:npg_UotWs0yJF6nH@ep-cool-math-adzpuxhu-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require")
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_recycle": 300,
    "pool_pre_ping": True,
}
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Initialize extensions
db.init_app(app)
login_manager.init_app(app)
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'info'

@login_manager.user_loader
def load_user(user_id):
    from models import User
    return User.query.get(int(user_id))

# Register blueprints
from auth import auth_bp
from routes import main_bp

app.register_blueprint(auth_bp)
app.register_blueprint(main_bp)

with app.app_context():
    # Import models to ensure tables are created
    import models
    db.create_all()
    
    # Create default admin user if none exists
    from models import User, Department, Title
    from werkzeug.security import generate_password_hash
    
    try:
        if not User.query.filter_by(username='admin').first():
            # Create default department and title
            admin_dept = Department.query.filter_by(name='Administration').first()
            if not admin_dept:
                admin_dept = Department()
                admin_dept.name = 'Administration'
                admin_dept.code = 'ADMIN'
                db.session.add(admin_dept)
            
            admin_title = Title.query.filter_by(name='System Administrator').first()
            if not admin_title:
                admin_title = Title()
                admin_title.name = 'System Administrator'
                admin_title.code = 'SYSADMIN'
                db.session.add(admin_title)
            
            db.session.commit()
            
            admin_user = User()
            admin_user.username = 'admin'
            admin_user.email = 'admin@pulse.local'
            admin_user.password_hash = generate_password_hash('admin123')
            admin_user.first_name = 'System'
            admin_user.last_name = 'Administrator'
            admin_user.employee_id = 'ADMIN001'
            admin_user.role = 'admin'
            admin_user.status = 'active'
            admin_user.department_id = admin_dept.id
            admin_user.title_id = admin_title.id
            
            db.session.add(admin_user)
            db.session.commit()
            print("Default admin user created: admin/admin123")
    except Exception as e:
        print(f"Error creating default admin user: {e}")
        db.session.rollback()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
