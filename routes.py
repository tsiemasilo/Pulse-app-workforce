from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app import db
from models import User, Department, Title, System, Workgroup, UserAccessRequest, AttendanceRecord, Asset, AssetAssignment
from forms import UserAccessRequestForm, AttendanceForm, AssetAssignmentForm, UserForm, ApprovalForm
from datetime import datetime, date
from notifications import send_notification

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
@login_required
def dashboard():
    # Get dashboard statistics
    stats = {
        'pending_requests': UserAccessRequest.query.filter_by(status='pending').count(),
        'total_employees': User.query.filter_by(status='active').count(),
        'assets_assigned': AssetAssignment.query.filter_by(status='active').count(),
        'attendance_today': AttendanceRecord.query.filter_by(date=date.today()).count()
    }
    
    # Get recent activities based on user role
    recent_requests = []
    if current_user.role == 'admin':
        recent_requests = UserAccessRequest.query.order_by(UserAccessRequest.created_at.desc()).limit(5).all()
    elif current_user.role in ['manager', 'team_leader']:
        # Show requests for their team members
        team_member_ids = [u.id for u in current_user.get_team_members()]
        recent_requests = UserAccessRequest.query.filter(
            UserAccessRequest.user_id.in_(team_member_ids)
        ).order_by(UserAccessRequest.created_at.desc()).limit(5).all()
    
    return render_template('dashboard.html', stats=stats, recent_requests=recent_requests)

# User Access Management Routes
@main_bp.route('/user-access')
@login_required
def user_access_index():
    # Filter requests based on user role
    if current_user.role == 'admin':
        requests = UserAccessRequest.query.order_by(UserAccessRequest.created_at.desc()).all()
    elif current_user.role in ['manager', 'team_leader']:
        # Show requests for their team members or requests they made
        team_member_ids = [u.id for u in current_user.get_team_members()]
        requests = UserAccessRequest.query.filter(
            (UserAccessRequest.user_id.in_(team_member_ids)) |
            (UserAccessRequest.requested_by_id == current_user.id)
        ).order_by(UserAccessRequest.created_at.desc()).all()
    else:
        # Regular users can only see their own requests
        requests = UserAccessRequest.query.filter_by(requested_by_id=current_user.id).order_by(UserAccessRequest.created_at.desc()).all()
    
    return render_template('user_access/index.html', requests=requests)

@main_bp.route('/user-access/request', methods=['GET', 'POST'])
@login_required
def user_access_request():
    form = UserAccessRequestForm()
    
    # Populate choice fields
    form.user_id.choices = [(0, 'Create New User')] + [(u.id, f"{u.full_name} ({u.employee_id})") for u in User.query.filter_by(status='active').all()]
    form.workgroup_id.choices = [(0, 'Select Workgroup')] + [(w.id, w.name) for w in Workgroup.query.filter_by(is_active=True).all()]
    
    if form.validate_on_submit():
        # Create new access request
        access_request = UserAccessRequest(
            request_type=form.request_type.data,
            requested_by_id=current_user.id,
            requester_contact_email=form.requester_contact_email.data,
            requester_contact_phone=form.requester_contact_phone.data,
            user_id=form.user_id.data if form.user_id.data > 0 else None,
            user_full_name=form.user_full_name.data,
            user_employee_id=form.user_employee_id.data,
            user_position=form.user_position.data,
            user_department=form.user_department.data,
            user_manager_name=form.user_manager_name.data,
            user_manager_contact=form.user_manager_contact.data,
            user_location=form.user_location.data,
            systems_requested=form.systems_requested.data,
            access_level_requested=form.access_level_requested.data,
            reason_for_access=form.reason_for_access.data,
            workgroup_id=form.workgroup_id.data if form.workgroup_id.data > 0 else None,
            workgroup_role=form.workgroup_role.data,
            workgroup_duration=form.workgroup_duration.data,
            termination_date=form.termination_date.data,
            termination_reason=form.termination_reason.data,
            tickets_reassigned=form.tickets_reassigned.data
        )
        
        db.session.add(access_request)
        db.session.commit()
        
        # Send notification to relevant parties
        send_notification(access_request, 'new_request')
        
        flash('Access request submitted successfully!', 'success')
        return redirect(url_for('main.user_access_index'))
    
    return render_template('user_access/request_form.html', form=form)

@main_bp.route('/user-access/manage/<int:request_id>', methods=['GET', 'POST'])
@login_required
def manage_access_request(request_id):
    access_request = UserAccessRequest.query.get_or_404(request_id)
    
    # Check permissions
    if not current_user.can_approve_requests():
        flash('You do not have permission to manage this request.', 'error')
        return redirect(url_for('main.user_access_index'))
    
    approval_form = ApprovalForm()
    
    if request.method == 'POST':
        approval_type = request.form.get('approval_type')
        approved = request.form.get('approved') == 'on'
        notes = request.form.get('notes', '')
        
        # Update the appropriate approval field
        if approval_type == 'manager':
            access_request.manager_approved = approved
            access_request.manager_approved_at = datetime.utcnow()
            access_request.manager_approved_by = current_user.full_name
        elif approval_type == 'wfm':
            access_request.wfm_approved = approved
            access_request.wfm_approved_at = datetime.utcnow()
            access_request.wfm_approved_by = current_user.full_name
        elif approval_type == 'hr':
            access_request.hr_approved = approved
            access_request.hr_approved_at = datetime.utcnow()
            access_request.hr_approved_by = current_user.full_name
        elif approval_type == 'km':
            access_request.km_approved = approved
            access_request.km_approved_at = datetime.utcnow()
            access_request.km_approved_by = current_user.full_name
        elif approval_type == 'admin':
            access_request.action_taken = notes
            access_request.date_action_completed = datetime.utcnow()
            access_request.administrator_name = current_user.full_name
            access_request.admin_notes = notes
            access_request.status = 'completed' if approved else 'rejected'
        
        db.session.commit()
        
        # Send notification about approval/rejection
        send_notification(access_request, 'approval_update')
        
        flash(f'Request {approval_type} approval updated successfully!', 'success')
        return redirect(url_for('main.manage_access_request', request_id=request_id))
    
    return render_template('user_access/manage_requests.html', 
                         access_request=access_request, 
                         approval_form=approval_form)

# Attendance Management Routes
@main_bp.route('/attendance')
@login_required
def attendance_index():
    # Get attendance records for current user's team or all if admin
    if current_user.role == 'admin':
        records = AttendanceRecord.query.order_by(AttendanceRecord.date.desc()).limit(50).all()
    elif current_user.role in ['manager', 'team_leader']:
        team_member_ids = [u.id for u in current_user.get_team_members()]
        records = AttendanceRecord.query.filter(
            AttendanceRecord.user_id.in_(team_member_ids)
        ).order_by(AttendanceRecord.date.desc()).limit(50).all()
    else:
        records = AttendanceRecord.query.filter_by(user_id=current_user.id).order_by(AttendanceRecord.date.desc()).limit(50).all()
    
    return render_template('attendance/index.html', records=records)

@main_bp.route('/attendance/manage', methods=['GET', 'POST'])
@login_required
def manage_attendance():
    form = AttendanceForm()
    
    # Populate employee choices based on user role
    if current_user.role == 'admin':
        employees = User.query.filter_by(status='active').all()
    elif current_user.role in ['manager', 'team_leader']:
        employees = current_user.get_team_members()
    else:
        employees = [current_user]
    
    form.user_id.choices = [(u.id, f"{u.full_name} ({u.employee_id})") for u in employees]
    
    # Get team leaders for new team assignment
    team_leaders = User.query.filter_by(role='team_leader', status='active').all()
    form.new_team_id.choices = [(0, 'No Change')] + [(tl.id, tl.full_name) for tl in team_leaders]
    
    if form.validate_on_submit():
        # Check if record already exists for this date
        existing_record = AttendanceRecord.query.filter_by(
            user_id=form.user_id.data,
            date=form.date.data
        ).first()
        
        if existing_record:
            # Update existing record
            existing_record.status = form.status.data
            existing_record.leave_type = form.leave_type.data
            existing_record.comment = form.comment.data
            existing_record.new_team_id = form.new_team_id.data if form.new_team_id.data > 0 else None
            existing_record.updated_at = datetime.utcnow()
            flash('Attendance record updated successfully!', 'success')
        else:
            # Create new record
            attendance_record = AttendanceRecord(
                user_id=form.user_id.data,
                date=form.date.data,
                status=form.status.data,
                leave_type=form.leave_type.data,
                comment=form.comment.data,
                new_team_id=form.new_team_id.data if form.new_team_id.data > 0 else None,
                created_by_id=current_user.id
            )
            db.session.add(attendance_record)
            flash('Attendance record created successfully!', 'success')
        
        db.session.commit()
        return redirect(url_for('main.attendance_index'))
    
    return render_template('attendance/manage.html', form=form)

# Asset Management Routes
@main_bp.route('/assets')
@login_required
def assets_index():
    assets = Asset.query.all()
    assignments = AssetAssignment.query.filter_by(status='active').all()
    return render_template('assets/index.html', assets=assets, assignments=assignments)

@main_bp.route('/assets/manage', methods=['GET', 'POST'])
@login_required
def manage_assets():
    form = AssetAssignmentForm()
    
    # Populate choices
    available_assets = Asset.query.filter_by(status='available').all()
    assigned_assets = Asset.query.filter_by(status='assigned').all()
    
    form.asset_id.choices = [(a.id, f"{a.asset_type} - {a.serial_number}") for a in available_assets + assigned_assets]
    
    if current_user.role == 'admin':
        employees = User.query.filter_by(status='active').all()
    elif current_user.role in ['manager', 'team_leader']:
        employees = current_user.get_team_members()
    else:
        employees = [current_user]
    
    form.user_id.choices = [(u.id, f"{u.full_name} ({u.employee_id})") for u in employees]
    
    if form.validate_on_submit():
        asset = Asset.query.get(form.asset_id.data)
        
        if form.action.data == 'assign':
            # Book out asset
            if asset.status != 'available':
                flash('Asset is not available for assignment!', 'error')
                return redirect(url_for('main.manage_assets'))
            
            assignment = AssetAssignment(
                asset_id=form.asset_id.data,
                user_id=form.user_id.data,
                comment=form.comment.data,
                assigned_by_id=current_user.id
            )
            asset.status = 'assigned'
            db.session.add(assignment)
            flash('Asset assigned successfully!', 'success')
            
        elif form.action.data == 'return':
            # Book in asset
            active_assignment = AssetAssignment.query.filter_by(
                asset_id=form.asset_id.data,
                status='active'
            ).first()
            
            if not active_assignment:
                flash('No active assignment found for this asset!', 'error')
                return redirect(url_for('main.manage_assets'))
            
            active_assignment.returned_date = datetime.utcnow()
            active_assignment.status = 'returned'
            active_assignment.returned_by_id = current_user.id
            active_assignment.comment = form.comment.data
            asset.status = 'available'
            flash('Asset returned successfully!', 'success')
        
        db.session.commit()
        return redirect(url_for('main.assets_index'))
    
    return render_template('assets/manage.html', form=form)

# Admin Routes
@main_bp.route('/admin/users')
@login_required
def admin_users():
    if current_user.role != 'admin':
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('main.dashboard'))
    
    users = User.query.all()
    return render_template('admin/users.html', users=users)

@main_bp.route('/admin/users/new', methods=['GET', 'POST'])
@login_required
def admin_create_user():
    if current_user.role != 'admin':
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('main.dashboard'))
    
    form = UserForm()
    
    # Populate choices
    departments = Department.query.all()
    titles = Title.query.all()
    managers = User.query.filter(User.role.in_(['manager', 'team_leader'])).all()
    
    form.department_id.choices = [(d.id, d.name) for d in departments]
    form.title_id.choices = [(t.id, t.name) for t in titles]
    form.manager_id.choices = [(0, 'No Manager')] + [(m.id, m.full_name) for m in managers]
    
    if form.validate_on_submit():
        from werkzeug.security import generate_password_hash
        
        user = User(
            username=form.username.data,
            email=form.email.data,
            password_hash=generate_password_hash(form.password.data or 'default123'),
            first_name=form.first_name.data,
            last_name=form.last_name.data,
            employee_id=form.employee_id.data,
            role=form.role.data,
            status=form.status.data,
            phone=form.phone.data,
            location=form.location.data,
            department_id=form.department_id.data,
            title_id=form.title_id.data,
            manager_id=form.manager_id.data if form.manager_id.data > 0 else None
        )
        
        db.session.add(user)
        db.session.commit()
        
        flash('User created successfully!', 'success')
        return redirect(url_for('main.admin_users'))
    
    return render_template('admin/users.html', form=form, users=User.query.all())

@main_bp.route('/api/user/<int:user_id>')
@login_required
def get_user_details(user_id):
    user = User.query.get_or_404(user_id)
    return jsonify({
        'full_name': user.full_name,
        'employee_id': user.employee_id,
        'position': user.title.name if user.title else '',
        'department': user.department.name if user.department else '',
        'manager_name': user.manager.full_name if user.manager else '',
        'location': user.location or ''
    })
