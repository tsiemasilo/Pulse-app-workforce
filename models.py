from app import db
from flask_login import UserMixin
from datetime import datetime
from sqlalchemy import func

class Department(db.Model):
    __tablename__ = 'departments'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    code = db.Column(db.String(20), nullable=False, unique=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    employees = db.relationship('User', backref='department', lazy=True)

class Title(db.Model):
    __tablename__ = 'titles'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    code = db.Column(db.String(20), nullable=False, unique=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    employees = db.relationship('User', backref='title', lazy=True)

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    employee_id = db.Column(db.String(20), unique=True, nullable=False)
    role = db.Column(db.String(20), nullable=False, default='agent')  # admin, manager, team_leader, agent
    status = db.Column(db.String(20), nullable=False, default='active')  # active, inactive, terminated
    phone = db.Column(db.String(20))
    location = db.Column(db.String(100))
    hire_date = db.Column(db.Date, default=datetime.utcnow)
    termination_date = db.Column(db.Date)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Foreign Keys
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id'), nullable=False)
    title_id = db.Column(db.Integer, db.ForeignKey('titles.id'), nullable=False)
    manager_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    # Relationships
    manager = db.relationship('User', remote_side=[id], backref='subordinates')
    access_requests = db.relationship('UserAccessRequest', foreign_keys='UserAccessRequest.user_id', backref='user', lazy=True)
    requested_access = db.relationship('UserAccessRequest', foreign_keys='UserAccessRequest.requested_by_id', backref='requester', lazy=True)
    attendance_records = db.relationship('AttendanceRecord', foreign_keys='AttendanceRecord.user_id', backref='employee', lazy=True)
    asset_assignments = db.relationship('AssetAssignment', foreign_keys='AssetAssignment.user_id', backref='employee', lazy=True)
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"
    
    def can_approve_requests(self):
        return self.role in ['admin', 'manager']
    
    def get_team_members(self):
        if self.role in ['manager', 'team_leader']:
            return User.query.filter_by(manager_id=self.id).all()
        return []

class System(db.Model):
    __tablename__ = 'systems'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    code = db.Column(db.String(20), nullable=False, unique=True)
    description = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Workgroup(db.Model):
    __tablename__ = 'workgroups'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    code = db.Column(db.String(20), nullable=False, unique=True)
    description = db.Column(db.Text)
    system_id = db.Column(db.Integer, db.ForeignKey('systems.id'), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    system = db.relationship('System', backref='workgroups')

class UserAccessRequest(db.Model):
    __tablename__ = 'user_access_requests'
    
    id = db.Column(db.Integer, primary_key=True)
    request_type = db.Column(db.String(20), nullable=False)  # new_access, role_change, termination, add_workgroup, remove_workgroup
    status = db.Column(db.String(20), nullable=False, default='pending')  # pending, approved, rejected, completed
    
    # Request Details
    date_requested = db.Column(db.DateTime, default=datetime.utcnow)
    requested_by_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    requester_contact_email = db.Column(db.String(120))
    requester_contact_phone = db.Column(db.String(20))
    
    # User Details
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    user_full_name = db.Column(db.String(100))
    user_employee_id = db.Column(db.String(20))
    user_position = db.Column(db.String(100))
    user_department = db.Column(db.String(100))
    user_manager_name = db.Column(db.String(100))
    user_manager_contact = db.Column(db.String(100))
    user_location = db.Column(db.String(100))
    
    # Access/Role Change Details
    systems_requested = db.Column(db.Text)  # JSON string of system IDs
    access_level_requested = db.Column(db.String(100))
    reason_for_access = db.Column(db.Text)
    
    # Workgroup Details
    workgroup_id = db.Column(db.Integer, db.ForeignKey('workgroups.id'))
    workgroup_role = db.Column(db.String(20))  # member, leader
    workgroup_duration = db.Column(db.String(50))
    
    # Termination Details
    termination_date = db.Column(db.Date)
    termination_reason = db.Column(db.Text)
    tickets_reassigned = db.Column(db.Boolean)
    
    # Approvals
    manager_approved = db.Column(db.Boolean)
    manager_approved_at = db.Column(db.DateTime)
    manager_approved_by = db.Column(db.String(100))
    
    wfm_approved = db.Column(db.Boolean)
    wfm_approved_at = db.Column(db.DateTime)
    wfm_approved_by = db.Column(db.String(100))
    
    hr_approved = db.Column(db.Boolean)
    hr_approved_at = db.Column(db.DateTime)
    hr_approved_by = db.Column(db.String(100))
    
    km_approved = db.Column(db.Boolean)
    km_approved_at = db.Column(db.DateTime)
    km_approved_by = db.Column(db.String(100))
    
    # Administrator Action
    action_taken = db.Column(db.Text)
    date_action_completed = db.Column(db.DateTime)
    administrator_name = db.Column(db.String(100))
    admin_notes = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    workgroup = db.relationship('Workgroup', backref='access_requests')

class AttendanceRecord(db.Model):
    __tablename__ = 'attendance_records'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    date = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    status = db.Column(db.String(20), nullable=False)  # at_work, leave, absent, moved_temp, moved_perm
    leave_type = db.Column(db.String(50))  # sick, vacation, personal, etc.
    comment = db.Column(db.Text)
    new_team_id = db.Column(db.Integer, db.ForeignKey('users.id'))  # If moved to new team leader
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Relationships
    new_team_leader = db.relationship('User', foreign_keys=[new_team_id], backref='managed_team_changes')
    created_by = db.relationship('User', foreign_keys=[created_by_id], backref='created_attendance_records')

class Asset(db.Model):
    __tablename__ = 'assets'
    
    id = db.Column(db.Integer, primary_key=True)
    asset_type = db.Column(db.String(50), nullable=False, default='laptop')
    serial_number = db.Column(db.String(100), unique=True, nullable=False)
    model = db.Column(db.String(100))
    manufacturer = db.Column(db.String(100))
    status = db.Column(db.String(20), nullable=False, default='available')  # available, assigned, maintenance, missing
    condition = db.Column(db.String(20), default='good')  # good, fair, poor
    purchase_date = db.Column(db.Date)
    warranty_expiry = db.Column(db.Date)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class AssetAssignment(db.Model):
    __tablename__ = 'asset_assignments'
    
    id = db.Column(db.Integer, primary_key=True)
    asset_id = db.Column(db.Integer, db.ForeignKey('assets.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    assigned_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    returned_date = db.Column(db.DateTime)
    status = db.Column(db.String(20), nullable=False, default='active')  # active, returned, missing
    comment = db.Column(db.Text)
    
    assigned_by_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    returned_by_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    asset = db.relationship('Asset', backref='assignments')
    assigned_by = db.relationship('User', foreign_keys=[assigned_by_id], backref='assigned_assets')
    returned_by = db.relationship('User', foreign_keys=[returned_by_id], backref='returned_assets')
