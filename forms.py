from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, TextAreaField, DateField, BooleanField, HiddenField, PasswordField
from wtforms.validators import DataRequired, Email, Optional, Length
from wtforms.widgets import CheckboxInput
from models import Department, Title, System, Workgroup, User

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])

class UserAccessRequestForm(FlaskForm):
    # Section 1: Request Details
    request_type = SelectField('Request Type', 
                              choices=[
                                  ('new_access', 'New User Access'),
                                  ('role_change', 'Role Change'),
                                  ('termination', 'Termination'),
                                  ('add_workgroup', 'Add User to Workgroup'),
                                  ('remove_workgroup', 'Remove User from Workgroup')
                              ],
                              validators=[DataRequired()])
    
    requester_contact_email = StringField('Contact Email', validators=[DataRequired(), Email()])
    requester_contact_phone = StringField('Contact Phone', validators=[Optional()])
    
    # Section 2: User Details
    user_id = SelectField('Select Existing User', choices=[], coerce=int, validators=[Optional()])
    user_full_name = StringField('Full Name', validators=[Optional()])
    user_employee_id = StringField('Employee ID', validators=[Optional()])
    user_position = StringField('Position/Role', validators=[Optional()])
    user_department = StringField('Department', validators=[Optional()])
    user_manager_name = StringField('Manager Name & Position', validators=[Optional()])
    user_manager_contact = StringField('Manager Contact', validators=[Optional()])
    user_location = StringField('User Location', validators=[Optional()])
    
    # Section 3: New Access / Role Change Details
    systems_requested = TextAreaField('Systems to Access', validators=[Optional()])
    access_level_requested = StringField('Access Level or Role Profile', validators=[Optional()])
    reason_for_access = TextAreaField('Reason for Access/Role Change', validators=[Optional()])
    
    # Section 4: Workgroup Details
    workgroup_id = SelectField('Workgroup/Queue', choices=[], coerce=int, validators=[Optional()])
    workgroup_role = SelectField('Role', 
                                choices=[('member', 'Member'), ('leader', 'Leader')],
                                validators=[Optional()])
    workgroup_duration = StringField('Duration', validators=[Optional()])
    
    # Section 5: Termination Details
    termination_date = DateField('Termination Date', validators=[Optional()])
    termination_reason = TextAreaField('Reason for Termination', validators=[Optional()])
    tickets_reassigned = BooleanField('Are all tickets reassigned?')

class AttendanceForm(FlaskForm):
    user_id = SelectField('Employee', choices=[], coerce=int, validators=[DataRequired()])
    date = DateField('Date', validators=[DataRequired()])
    status = SelectField('Status', 
                        choices=[
                            ('at_work', 'At Work'),
                            ('leave', 'On Leave'),
                            ('absent', 'Absent'),
                            ('moved_temp', 'Moved - Temporary'),
                            ('moved_perm', 'Moved - Permanent')
                        ],
                        validators=[DataRequired()])
    leave_type = SelectField('Leave Type',
                           choices=[
                               ('', 'Not Applicable'),
                               ('sick', 'Sick Leave'),
                               ('vacation', 'Vacation'),
                               ('personal', 'Personal Leave'),
                               ('maternity', 'Maternity Leave'),
                               ('emergency', 'Emergency Leave')
                           ],
                           validators=[Optional()])
    comment = TextAreaField('Comment', validators=[Optional()])
    new_team_id = SelectField('New Team Leader', choices=[], coerce=int, validators=[Optional()])

class AssetAssignmentForm(FlaskForm):
    asset_id = SelectField('Asset', choices=[], coerce=int, validators=[DataRequired()])
    user_id = SelectField('Employee', choices=[], coerce=int, validators=[DataRequired()])
    action = SelectField('Action',
                        choices=[
                            ('assign', 'Book Out'),
                            ('return', 'Book In')
                        ],
                        validators=[DataRequired()])
    comment = TextAreaField('Comment', validators=[Optional()])

class UserForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=64)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    first_name = StringField('First Name', validators=[DataRequired(), Length(max=50)])
    last_name = StringField('Last Name', validators=[DataRequired(), Length(max=50)])
    employee_id = StringField('Employee ID', validators=[DataRequired(), Length(max=20)])
    role = SelectField('Role',
                      choices=[
                          ('agent', 'Agent'),
                          ('team_leader', 'Team Leader'),
                          ('manager', 'Manager'),
                          ('admin', 'Administrator')
                      ],
                      validators=[DataRequired()])
    status = SelectField('Status',
                        choices=[
                            ('active', 'Active'),
                            ('inactive', 'Inactive'),
                            ('terminated', 'Terminated')
                        ],
                        validators=[DataRequired()])
    phone = StringField('Phone', validators=[Optional(), Length(max=20)])
    location = StringField('Location', validators=[Optional(), Length(max=100)])
    department_id = SelectField('Department', choices=[], coerce=int, validators=[DataRequired()])
    title_id = SelectField('Title', choices=[], coerce=int, validators=[DataRequired()])
    manager_id = SelectField('Manager', choices=[], coerce=int, validators=[Optional()])
    password = PasswordField('Password', validators=[Optional(), Length(min=6)])

class ApprovalForm(FlaskForm):
    approval_type = HiddenField()
    approved = BooleanField('Approved')
    notes = TextAreaField('Notes/Comments', validators=[Optional()])
