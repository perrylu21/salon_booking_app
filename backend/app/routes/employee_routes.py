"""
Employee API routes.
Handles employee management and information.
"""

from flask import Blueprint, request, jsonify
from app.models import db, Employee
from sqlalchemy import or_

bp = Blueprint('employees', __name__)

@bp.route('/', methods=['GET'])
def get_employees():
    """
    Get all employees with optional filtering.
    Query parameters:
    - search: Search by name or employee_id
    - role: Filter by role
    - department: Filter by department
    - is_active: Filter by active status
    - is_available: Filter by availability
    """
    try:
        # Get query parameters
        search = request.args.get('search')
        role = request.args.get('role')
        department = request.args.get('department')
        is_active = request.args.get('is_active')
        is_available = request.args.get('is_available')
        
        # Build query
        query = Employee.query
        
        # Apply filters
        if search:
            query = query.filter(
                or_(
                    Employee.name.ilike(f'%{search}%'),
                    Employee.employee_id.ilike(f'%{search}%')
                )
            )
        if role:
            query = query.filter(Employee.role == role)
        if department:
            query = query.filter(Employee.department == department)
        if is_active is not None:
            query = query.filter(Employee.is_active == (is_active.lower() == 'true'))
        if is_available is not None:
            query = query.filter(Employee.is_available == (is_available.lower() == 'true'))
        
        # Execute query
        employees = query.order_by(Employee.name).all()
        
        # Convert to dictionary format
        result = [employee.to_dict() for employee in employees]
        
        return jsonify({
            'success': True,
            'data': result,
            'count': len(result)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@bp.route('/<int:employee_id>', methods=['GET'])
def get_employee(employee_id):
    """Get a specific employee by ID."""
    try:
        employee = Employee.get_by_id(employee_id)
        if not employee:
            return jsonify({
                'success': False,
                'error': 'Employee not found'
            }), 404
        
        return jsonify({
            'success': True,
            'data': employee.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@bp.route('/', methods=['POST'])
def create_employee():
    """Create a new employee."""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['name', 'phone', 'employee_id', 'role', 'hire_date']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400
        
        # Check if employee_id already exists
        existing_employee = Employee.query.filter_by(employee_id=data['employee_id']).first()
        if existing_employee:
            return jsonify({
                'success': False,
                'error': 'Employee ID already exists'
            }), 409
        
        # Check if phone already exists
        existing_phone = Employee.query.filter_by(phone=data['phone']).first()
        if existing_phone:
            return jsonify({
                'success': False,
                'error': 'Phone number already exists'
            }), 409
        
        # Parse hire date
        from datetime import datetime
        hire_date = datetime.strptime(data['hire_date'], '%Y-%m-%d').date()
        
        # Create employee
        employee = Employee(
            name=data['name'],
            phone=data['phone'],
            email=data.get('email'),
            employee_id=data['employee_id'],
            role=data['role'],
            department=data.get('department'),
            hire_date=hire_date,
            hourly_rate=data.get('hourly_rate'),
            commission_rate=data.get('commission_rate'),
            max_hours_per_week=data.get('max_hours_per_week', 40),
            preferred_start_time=datetime.strptime(data['preferred_start_time'], '%H:%M').time() if data.get('preferred_start_time') else None,
            preferred_end_time=datetime.strptime(data['preferred_end_time'], '%H:%M').time() if data.get('preferred_end_time') else None,
            notes=data.get('notes', '')
        )
        
        # Set skills if provided
        if data.get('skills'):
            employee.set_skills_list(data['skills'])
        
        # Set days off if provided
        if data.get('days_off'):
            employee.set_days_off_list(data['days_off'])
        
        employee.save()
        
        return jsonify({
            'success': True,
            'data': employee.to_dict(),
            'message': 'Employee created successfully'
        }), 201
        
    except ValueError as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@bp.route('/<int:employee_id>', methods=['PUT'])
def update_employee(employee_id):
    """Update an existing employee."""
    try:
        employee = Employee.get_by_id(employee_id)
        if not employee:
            return jsonify({
                'success': False,
                'error': 'Employee not found'
            }), 404
        
        data = request.get_json()
        
        # Update allowed fields
        if 'name' in data:
            employee.name = data['name']
        if 'phone' in data:
            # Check if new phone already exists
            existing_employee = Employee.query.filter(
                and_(Employee.phone == data['phone'], Employee.id != employee_id)
            ).first()
            if existing_employee:
                return jsonify({
                    'success': False,
                    'error': 'Phone number already exists'
                }), 409
            employee.phone = data['phone']
        if 'email' in data:
            employee.email = data['email']
        if 'role' in data:
            employee.role = data['role']
        if 'department' in data:
            employee.department = data['department']
        if 'hourly_rate' in data:
            employee.hourly_rate = data['hourly_rate']
        if 'commission_rate' in data:
            employee.commission_rate = data['commission_rate']
        if 'max_hours_per_week' in data:
            employee.max_hours_per_week = data['max_hours_per_week']
        if 'is_active' in data:
            employee.is_active = data['is_active']
        if 'is_available' in data:
            employee.is_available = data['is_available']
        if 'notes' in data:
            employee.notes = data['notes']
        
        # Update time preferences
        if 'preferred_start_time' in data:
            employee.preferred_start_time = datetime.strptime(data['preferred_start_time'], '%H:%M').time() if data['preferred_start_time'] else None
        if 'preferred_end_time' in data:
            employee.preferred_end_time = datetime.strptime(data['preferred_end_time'], '%H:%M').time() if data['preferred_end_time'] else None
        
        # Update skills
        if 'skills' in data:
            employee.set_skills_list(data['skills'])
        
        # Update days off
        if 'days_off' in data:
            employee.set_days_off_list(data['days_off'])
        
        employee.save()
        
        return jsonify({
            'success': True,
            'data': employee.to_dict(),
            'message': 'Employee updated successfully'
        }), 200
        
    except ValueError as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@bp.route('/<int:employee_id>', methods=['DELETE'])
def delete_employee(employee_id):
    """Delete an employee (soft delete by setting is_active to False)."""
    try:
        employee = Employee.get_by_id(employee_id)
        if not employee:
            return jsonify({
                'success': False,
                'error': 'Employee not found'
            }), 404
        
        # Soft delete - set is_active to False
        employee.is_active = False
        employee.is_available = False
        employee.save()
        
        return jsonify({
            'success': True,
            'message': 'Employee deactivated successfully'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@bp.route('/<int:employee_id>/availability', methods=['GET'])
def get_employee_availability(employee_id):
    """Get employee's availability for a specific day."""
    try:
        employee = Employee.get_by_id(employee_id)
        if not employee:
            return jsonify({
                'success': False,
                'error': 'Employee not found'
            }), 404
        
        day_of_week = request.args.get('day_of_week')
        if not day_of_week:
            return jsonify({
                'success': False,
                'error': 'day_of_week parameter is required'
            }), 400
        
        # Check if employee is available on this day
        is_available = employee.is_available_on_day(day_of_week)
        
        # Get schedule for this day
        from app.models import Schedule
        schedule = Schedule.query.filter(
            and_(
                Schedule.employee_id == employee_id,
                Schedule.day_of_week == day_of_week,
                Schedule.is_active == True
            )
        ).first()
        
        schedule_data = None
        if schedule:
            schedule_data = schedule.to_dict()
        
        return jsonify({
            'success': True,
            'data': {
                'employee_id': employee_id,
                'day_of_week': day_of_week,
                'is_available': is_available,
                'schedule': schedule_data
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@bp.route('/roles', methods=['GET'])
def get_employee_roles():
    """Get all unique employee roles."""
    try:
        roles = db.session.query(Employee.role).distinct().all()
        role_list = [role[0] for role in roles if role[0]]
        
        return jsonify({
            'success': True,
            'data': role_list
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@bp.route('/departments', methods=['GET'])
def get_employee_departments():
    """Get all unique employee departments."""
    try:
        departments = db.session.query(Employee.department).distinct().all()
        department_list = [dept[0] for dept in departments if dept[0]]
        
        return jsonify({
            'success': True,
            'data': department_list
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
