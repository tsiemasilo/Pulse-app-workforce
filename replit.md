# Overview

Pulse Application is a comprehensive enterprise management system built with Flask that handles user access management, attendance tracking, asset management, and software license management. The application features role-based authentication with different access levels (admin, manager, team leader, agent) and provides a centralized platform for managing organizational operations, including employee onboarding/offboarding, equipment assignments, and attendance monitoring.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Frontend Architecture
- **Framework**: Server-side rendered Flask application using Jinja2 templates
- **UI Framework**: Bootstrap 5 with dark theme for responsive design
- **Styling**: Custom CSS with CSS variables for theming and Font Awesome icons
- **JavaScript**: Vanilla JavaScript with Bootstrap components for interactive features
- **Form Handling**: Flask-WTF for form validation and CSRF protection

## Backend Architecture
- **Framework**: Flask web framework with blueprint-based modular structure
- **Database ORM**: SQLAlchemy with Flask-SQLAlchemy extension using DeclarativeBase
- **Authentication**: Flask-Login for session management with role-based access control
- **Security**: Werkzeug password hashing and ProxyFix middleware for deployment
- **Configuration**: Environment-based configuration with fallback defaults

## Data Architecture
- **Database**: PostgreSQL (specifically Neon cloud database)
- **Schema Design**: Relational model with proper foreign key relationships
- **Key Models**: User, Department, Title, UserAccessRequest, AttendanceRecord, Asset, AssetAssignment
- **Connection Management**: Connection pooling with recycle and pre-ping settings

## Authentication & Authorization
- **Session Management**: Flask-Login with user loader function
- **Role Hierarchy**: Four-tier system (admin, manager, team_leader, agent)
- **Access Control**: Route-level protection with role-based view filtering
- **Password Security**: Werkzeug password hashing for credential storage

## Application Structure
- **Blueprint Organization**: Separate blueprints for authentication and main application routes
- **Form Management**: Centralized form definitions with validation rules
- **Notification System**: Email notification framework for access request workflows
- **Asset Management**: Complete lifecycle tracking for equipment and resources

# External Dependencies

## Database Services
- **Neon PostgreSQL**: Cloud-hosted PostgreSQL database with SSL connection requirement
- **Connection String**: Environment-configured with fallback to development database

## Email Services
- **SMTP Integration**: Placeholder implementation for email notifications (production-ready structure)
- **Notification System**: Automated emails for access request workflows and status updates

## Frontend Libraries
- **Bootstrap 5**: CDN-hosted UI framework with agent dark theme
- **Font Awesome 6**: Icon library for user interface elements
- **jQuery/JavaScript**: Client-side functionality and form validation

## Python Packages
- **Flask Ecosystem**: Flask, Flask-SQLAlchemy, Flask-Login, Flask-WTF
- **Database**: SQLAlchemy, psycopg2 (implied for PostgreSQL)
- **Security**: Werkzeug for password hashing and security utilities
- **Forms**: WTForms for form handling and validation

## Integration Points
- **HCMIS**: Human Capital Management Information System integration capability
- **Biometrics**: Attendance system integration for automated time tracking
- **Third-party Tools**: Altdesk, Kimai integration for external workflow management