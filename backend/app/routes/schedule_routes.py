"""
Schedule API routes.
Handles employee scheduling and shift management.
"""

from flask import Blueprint, request, jsonify
from app.models import db, Schedule, Employee
from datetime import datetime, date, time
from sqlalchemy import and_

bp = Blueprint('schedule', __name__)

@bp.route('/', methods=['GET'])
def get_schedules():
    """
    Get all schedules with optional filtering.
    Query parameters:
    - employee_id: Filter by employee ID
    - day_of_week: Filter by day of week
    - week_start_date: Filter by week start date
    - is_active: Filter by active status
    """
    try:
        # Get query parameters
        employee_id = request.args.get('employee_id', type=int)
        day_of_week = request.args.get('day_of_week')
        week_start_date = request.args.get('week_start_date')
        is_active = request.args.get('is_active')
        
        # Build query
        query = Schedule.query
        
        # Apply filters
        if employee_id:
            query = query.filter(Schedule.employee_id == employee_id)
        if day_of_week:
            query = query.filter(Schedule.day_of_week == day_of_week)
        if week_start_date:
            query = query.filter(Schedule.week_start_date == datetime.strptime(week_start_date, '%Y-%m-%d').date())
        if is_active is not None:
            query = query.filter(Schedule.is_active == (is_active.lower() == 'true'))
        
        # Execute query
        schedules = query.order_by(Schedule.week_start_date, Schedule.day_of_week, Schedule.start_time).all()
        
        # Convert to dictionary format
        result = []
        for schedule in schedules:
            schedule_data = schedule.to_dict()
            schedule_data['employee'] = schedule.employee.to_dict() if schedule.employee else None
            result.append(schedule_data)
        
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

@bp.route('/<int:schedule_id>', methods=['GET'])
def get_schedule(schedule_id):
    """Get a specific schedule by ID."""
    try:
        schedule = Schedule.get_by_id(schedule_id)
        if not schedule:
            return jsonify({
                'success': False,
                'error': 'Schedule not found'
            }), 404
        
        schedule_data = schedule.to_dict()
        schedule_data['employee'] = schedule.employee.to_dict() if schedule.employee else None
        
        return jsonify({
            'success': True,
            'data': schedule_data
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@bp.route('/', methods=['POST'])
def create_schedule():
    """Create a new schedule."""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['employee_id', 'day_of_week', 'start_time', 'end_time', 'week_start_date', 'week_end_date']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400
        
        # Validate employee exists
        employee = Employee.get_by_id(data['employee_id'])
        if not employee:
            return jsonify({
                'success': False,
                'error': 'Employee not found'
            }), 404
        
        # Parse dates and times
        week_start_date = datetime.strptime(data['week_start_date'], '%Y-%m-%d').date()
        week_end_date = datetime.strptime(data['week_end_date'], '%Y-%m-%d').date()
        start_time = datetime.strptime(data['start_time'], '%H:%M').time()
        end_time = datetime.strptime(data['end_time'], '%H:%M').time()
        
        # Validate time range
        if end_time <= start_time:
            return jsonify({
                'success': False,
                'error': 'End time must be after start time'
            }), 400
        
        # Check for existing schedule for the same employee, day, and week
        existing_schedule = Schedule.query.filter(
            and_(
                Schedule.employee_id == data['employee_id'],
                Schedule.day_of_week == data['day_of_week'],
                Schedule.week_start_date == week_start_date,
                Schedule.is_active == True
            )
        ).first()
        
        if existing_schedule:
            return jsonify({
                'success': False,
                'error': 'Schedule already exists for this employee, day, and week'
            }), 409
        
        # Create schedule
        schedule = Schedule(
            employee_id=data['employee_id'],
            day_of_week=data['day_of_week'],
            start_time=start_time,
            end_time=end_time,
            week_start_date=week_start_date,
            week_end_date=week_end_date,
            break_duration_minutes=data.get('break_duration_minutes', 0),
            break_start_time=datetime.strptime(data['break_start_time'], '%H:%M').time() if data.get('break_start_time') else None,
            notes=data.get('notes', '')
        )
        
        schedule.save()
        
        schedule_data = schedule.to_dict()
        schedule_data['employee'] = schedule.employee.to_dict()
        
        return jsonify({
            'success': True,
            'data': schedule_data,
            'message': 'Schedule created successfully'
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

@bp.route('/<int:schedule_id>', methods=['PUT'])
def update_schedule(schedule_id):
    """Update an existing schedule."""
    try:
        schedule = Schedule.get_by_id(schedule_id)
        if not schedule:
            return jsonify({
                'success': False,
                'error': 'Schedule not found'
            }), 404
        
        data = request.get_json()
        
        # Update allowed fields
        if 'start_time' in data:
            schedule.start_time = datetime.strptime(data['start_time'], '%H:%M').time()
        if 'end_time' in data:
            schedule.end_time = datetime.strptime(data['end_time'], '%H:%M').time()
        if 'break_duration_minutes' in data:
            schedule.break_duration_minutes = data['break_duration_minutes']
        if 'break_start_time' in data:
            schedule.break_start_time = datetime.strptime(data['break_start_time'], '%H:%M').time() if data['break_start_time'] else None
        if 'notes' in data:
            schedule.notes = data['notes']
        if 'is_active' in data:
            schedule.is_active = data['is_active']
        
        # Validate time range
        if schedule.end_time <= schedule.start_time:
            return jsonify({
                'success': False,
                'error': 'End time must be after start time'
            }), 400
        
        schedule.save()
        
        schedule_data = schedule.to_dict()
        schedule_data['employee'] = schedule.employee.to_dict()
        
        return jsonify({
            'success': True,
            'data': schedule_data,
            'message': 'Schedule updated successfully'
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

@bp.route('/<int:schedule_id>', methods=['DELETE'])
def delete_schedule(schedule_id):
    """Delete a schedule (soft delete by setting is_active to False)."""
    try:
        schedule = Schedule.get_by_id(schedule_id)
        if not schedule:
            return jsonify({
                'success': False,
                'error': 'Schedule not found'
            }), 404
        
        # Soft delete - set is_active to False
        schedule.is_active = False
        schedule.save()
        
        return jsonify({
            'success': True,
            'message': 'Schedule deactivated successfully'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@bp.route('/bulk', methods=['POST'])
def create_bulk_schedules():
    """Create multiple schedules at once."""
    try:
        data = request.get_json()
        schedules_data = data.get('schedules', [])
        
        if not schedules_data:
            return jsonify({
                'success': False,
                'error': 'No schedules provided'
            }), 400
        
        created_schedules = []
        errors = []
        
        for i, schedule_data in enumerate(schedules_data):
            try:
                # Validate required fields
                required_fields = ['employee_id', 'day_of_week', 'start_time', 'end_time', 'week_start_date', 'week_end_date']
                for field in required_fields:
                    if field not in schedule_data:
                        errors.append(f'Schedule {i+1}: Missing required field: {field}')
                        continue
                
                # Validate employee exists
                employee = Employee.get_by_id(schedule_data['employee_id'])
                if not employee:
                    errors.append(f'Schedule {i+1}: Employee not found')
                    continue
                
                # Parse dates and times
                week_start_date = datetime.strptime(schedule_data['week_start_date'], '%Y-%m-%d').date()
                week_end_date = datetime.strptime(schedule_data['week_end_date'], '%Y-%m-%d').date()
                start_time = datetime.strptime(schedule_data['start_time'], '%H:%M').time()
                end_time = datetime.strptime(schedule_data['end_time'], '%H:%M').time()
                
                # Validate time range
                if end_time <= start_time:
                    errors.append(f'Schedule {i+1}: End time must be after start time')
                    continue
                
                # Create schedule
                schedule = Schedule(
                    employee_id=schedule_data['employee_id'],
                    day_of_week=schedule_data['day_of_week'],
                    start_time=start_time,
                    end_time=end_time,
                    week_start_date=week_start_date,
                    week_end_date=week_end_date,
                    break_duration_minutes=schedule_data.get('break_duration_minutes', 0),
                    break_start_time=datetime.strptime(schedule_data['break_start_time'], '%H:%M').time() if schedule_data.get('break_start_time') else None,
                    notes=schedule_data.get('notes', '')
                )
                
                schedule.save()
                created_schedules.append(schedule.to_dict())
                
            except Exception as e:
                errors.append(f'Schedule {i+1}: {str(e)}')
                continue
        
        return jsonify({
            'success': True,
            'data': created_schedules,
            'count': len(created_schedules),
            'errors': errors,
            'message': f'Created {len(created_schedules)} schedules successfully'
        }), 201
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@bp.route('/week/<week_start_date>', methods=['GET'])
def get_week_schedules(week_start_date):
    """Get all schedules for a specific week."""
    try:
        week_start = datetime.strptime(week_start_date, '%Y-%m-%d').date()
        
        schedules = Schedule.query.filter(
            and_(
                Schedule.week_start_date == week_start,
                Schedule.is_active == True
            )
        ).order_by(Schedule.day_of_week, Schedule.start_time).all()
        
        # Group schedules by day
        week_schedules = {}
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        
        for day in days:
            week_schedules[day] = []
        
        for schedule in schedules:
            schedule_data = schedule.to_dict()
            schedule_data['employee'] = schedule.employee.to_dict() if schedule.employee else None
            week_schedules[schedule.day_of_week].append(schedule_data)
        
        return jsonify({
            'success': True,
            'data': week_schedules,
            'week_start_date': week_start_date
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
