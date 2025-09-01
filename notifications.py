import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from flask import current_app
import logging

def send_notification(access_request, notification_type):
    """
    Send email notifications for access requests
    This is a placeholder implementation - in production, you would integrate
    with your actual email service (SMTP, SendGrid, etc.)
    """
    try:
        subject = ""
        body = ""
        
        # Log the notification instead of actually sending email
        # In production, replace this with actual email sending
        
        if notification_type == 'new_request':
            subject = f"New Access Request - {access_request.request_type.replace('_', ' ').title()}"
            body = f"""
            A new access request has been submitted:
            
            Request Type: {access_request.request_type.replace('_', ' ').title()}
            Requested by: {access_request.requester.full_name if access_request.requester else 'Unknown'}
            User: {access_request.user_full_name or 'New User'}
            Date: {access_request.date_requested.strftime('%Y-%m-%d %H:%M')}
            
            Please review and approve this request in the Pulse Application.
            """
            
        elif notification_type == 'approval_update':
            subject = f"Access Request Update - {access_request.request_type.replace('_', ' ').title()}"
            body = f"""
            An access request has been updated:
            
            Request Type: {access_request.request_type.replace('_', ' ').title()}
            User: {access_request.user_full_name or 'New User'}
            Status: {access_request.status.title()}
            
            View the request details in the Pulse Application for more information.
            """
        
        # In production, send actual email here
        # For now, just log the notification
        if subject and body:
            current_app.logger.info(f"NOTIFICATION: {subject}")
            current_app.logger.info(f"BODY: {body}")
        
        # Example email sending code (uncomment and configure for production):
        """
        smtp_server = os.getenv('SMTP_SERVER', 'localhost')
        smtp_port = int(os.getenv('SMTP_PORT', '587'))
        smtp_username = os.getenv('SMTP_USERNAME', '')
        smtp_password = os.getenv('SMTP_PASSWORD', '')
        
        msg = MIMEMultipart()
        msg['From'] = smtp_username
        msg['To'] = access_request.requester_contact_email
        msg['Subject'] = subject
        
        msg.attach(MIMEText(body, 'plain'))
        
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(smtp_username, smtp_password)
        text = msg.as_string()
        server.sendmail(smtp_username, access_request.requester_contact_email, text)
        server.quit()
        """
        
    except Exception as e:
        current_app.logger.error(f"Failed to send notification: {str(e)}")

def send_attendance_notification(attendance_record):
    """Send notification for attendance updates"""
    try:
        subject = f"Attendance Update - {attendance_record.employee.full_name}"
        body = f"""
        Attendance record updated:
        
        Employee: {attendance_record.employee.full_name}
        Date: {attendance_record.date.strftime('%Y-%m-%d')}
        Status: {attendance_record.status.replace('_', ' ').title()}
        Comment: {attendance_record.comment or 'None'}
        
        Updated by: {attendance_record.created_by.full_name}
        """
        
        current_app.logger.info(f"ATTENDANCE NOTIFICATION: {subject}")
        current_app.logger.info(f"BODY: {body}")
        
    except Exception as e:
        current_app.logger.error(f"Failed to send attendance notification: {str(e)}")

def send_asset_notification(asset_assignment, action):
    """Send notification for asset assignments"""
    try:
        subject = f"Asset {action.title()} - {asset_assignment.asset.serial_number}"
        body = f"""
        Asset {action}:
        
        Asset: {asset_assignment.asset.asset_type} - {asset_assignment.asset.serial_number}
        Employee: {asset_assignment.employee.full_name}
        Action: {action.title()}
        Date: {asset_assignment.assigned_date.strftime('%Y-%m-%d %H:%M')}
        Comment: {asset_assignment.comment or 'None'}
        
        Managed by: {asset_assignment.assigned_by.full_name}
        """
        
        current_app.logger.info(f"ASSET NOTIFICATION: {subject}")
        current_app.logger.info(f"BODY: {body}")
        
    except Exception as e:
        current_app.logger.error(f"Failed to send asset notification: {str(e)}")
