"""
Booking API routes.
Handles appointment booking, management, and status updates.
"""

from flask import Blueprint, request, jsonify
from app.models import db, Booking, Member, Employee, Service
from datetime import datetime, date, time
from sqlalchemy import and_, or_

bp = Blueprint('bookings', __name__)

@bp.route('/', methods=['GET'])
def get_bookings():
    """
    Get all bookings with optional filtering.
    Query parameters:
    - status: Filter by booking status
    - member_id: Filter by member ID
    - employee_id: Filter by employee ID
    - date: Filter by appointment date (YYYY-MM-DD)
    - date_range: Filter by date range (start_date,end_date)
    """
    try:
        # Get query parameters
        status = request.args.get('status')
        member_id = request.args.get('member_id', type=int)
        employee_id = request.args.get('employee_id', type=int)
        appointment_date = request.args.get('date')
        date_range = request.args.get('date_range')
        
        # Build query
        query = Booking.query
        
        # Apply filters
        if status:
            query = query.filter(Booking.status == status)
        if member_id:
            query = query.filter(Booking.member_id == member_id)
        if employee_id:
            query = query.filter(Booking.employee_id == employee_id)
        if appointment_date:
            query = query.filter(Booking.appointment_date == datetime.strptime(appointment_date, '%Y-%m-%d').date())
        if date_range:
            start_date, end_date = date_range.split(',')
            query = query.filter(
                and_(
                    Booking.appointment_date >= datetime.strptime(start_date, '%Y-%m-%d').date(),
                    Booking.appointment_date <= datetime.strptime(end_date, '%Y-%m-%d').date()
                )
            )
        
        # Execute query
        bookings = query.order_by(Booking.appointment_date, Booking.appointment_time).all()
        
        # Convert to dictionary format
        result = []
        for booking in bookings:
            booking_data = booking.to_dict()
            booking_data['member'] = booking.member.to_dict() if booking.member else None
            booking_data['employee'] = booking.employee.to_dict() if booking.employee else None
            booking_data['service'] = booking.service.to_dict() if booking.service else None
            result.append(booking_data)
        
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

@bp.route('/<int:booking_id>', methods=['GET'])
def get_booking(booking_id):
    """Get a specific booking by ID."""
    try:
        booking = Booking.get_by_id(booking_id)
        if not booking:
            return jsonify({
                'success': False,
                'error': 'Booking not found'
            }), 404
        
        booking_data = booking.to_dict()
        booking_data['member'] = booking.member.to_dict() if booking.member else None
        booking_data['employee'] = booking.employee.to_dict() if booking.employee else None
        booking_data['service'] = booking.service.to_dict() if booking.service else None
        
        return jsonify({
            'success': True,
            'data': booking_data
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@bp.route('/', methods=['POST'])
def create_booking():
    """Create a new booking."""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['member_id', 'employee_id', 'service_id', 'appointment_date', 'appointment_time']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400
        
        # Validate member exists
        member = Member.get_by_id(data['member_id'])
        if not member:
            return jsonify({
                'success': False,
                'error': 'Member not found'
            }), 404
        
        # Validate employee exists
        employee = Employee.get_by_id(data['employee_id'])
        if not employee:
            return jsonify({
                'success': False,
                'error': 'Employee not found'
            }), 404
        
        # Validate service exists
        service = Service.get_by_id(data['service_id'])
        if not service:
            return jsonify({
                'success': False,
                'error': 'Service not found'
            }), 404
        
        # Parse appointment date and time
        appointment_date = datetime.strptime(data['appointment_date'], '%Y-%m-%d').date()
        appointment_time = datetime.strptime(data['appointment_time'], '%H:%M').time()
        
        # Check for conflicts
        existing_booking = Booking.query.filter(
            and_(
                Booking.employee_id == data['employee_id'],
                Booking.appointment_date == appointment_date,
                Booking.appointment_time == appointment_time,
                Booking.status.in_(['scheduled', 'confirmed', 'in_progress'])
            )
        ).first()
        
        if existing_booking:
            return jsonify({
                'success': False,
                'error': 'Time slot is already booked'
            }), 409
        
        # Create booking
        booking = Booking(
            member_id=data['member_id'],
            employee_id=data['employee_id'],
            service_id=data['service_id'],
            appointment_date=appointment_date,
            appointment_time=appointment_time,
            duration_minutes=service.duration_minutes,
            total_price=service.price,
            final_price=service.price,
            notes=data.get('notes', ''),
            payment_method=data.get('payment_method', 'cash')
        )
        
        # Apply discount if provided
        if 'discount_percentage' in data or 'discount_amount' in data:
            booking.calculate_discount(
                discount_percentage=data.get('discount_percentage', 0),
                discount_amount=data.get('discount_amount', 0)
            )
        
        booking.save()
        
        # Return created booking
        booking_data = booking.to_dict()
        booking_data['member'] = booking.member.to_dict()
        booking_data['employee'] = booking.employee.to_dict()
        booking_data['service'] = booking.service.to_dict()
        
        return jsonify({
            'success': True,
            'data': booking_data,
            'message': 'Booking created successfully'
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

@bp.route('/<int:booking_id>', methods=['PUT'])
def update_booking(booking_id):
    """Update an existing booking."""
    try:
        booking = Booking.get_by_id(booking_id)
        if not booking:
            return jsonify({
                'success': False,
                'error': 'Booking not found'
            }), 404
        
        data = request.get_json()
        
        # Update allowed fields
        if 'notes' in data:
            booking.notes = data['notes']
        if 'payment_method' in data:
            booking.payment_method = data['payment_method']
        if 'discount_percentage' in data or 'discount_amount' in data:
            booking.calculate_discount(
                discount_percentage=data.get('discount_percentage', 0),
                discount_amount=data.get('discount_amount', 0)
            )
        
        booking.save()
        
        booking_data = booking.to_dict()
        booking_data['member'] = booking.member.to_dict() if booking.member else None
        booking_data['employee'] = booking.employee.to_dict() if booking.employee else None
        booking_data['service'] = booking.service.to_dict() if booking.service else None
        
        return jsonify({
            'success': True,
            'data': booking_data,
            'message': 'Booking updated successfully'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@bp.route('/<int:booking_id>/confirm', methods=['POST'])
def confirm_booking(booking_id):
    """Confirm a booking."""
    try:
        booking = Booking.get_by_id(booking_id)
        if not booking:
            return jsonify({
                'success': False,
                'error': 'Booking not found'
            }), 404
        
        booking.confirm()
        
        return jsonify({
            'success': True,
            'data': booking.to_dict(),
            'message': 'Booking confirmed successfully'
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

@bp.route('/<int:booking_id>/start', methods=['POST'])
def start_booking(booking_id):
    """Start a booking service."""
    try:
        booking = Booking.get_by_id(booking_id)
        if not booking:
            return jsonify({
                'success': False,
                'error': 'Booking not found'
            }), 404
        
        booking.start_service()
        
        return jsonify({
            'success': True,
            'data': booking.to_dict(),
            'message': 'Service started successfully'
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

@bp.route('/<int:booking_id>/complete', methods=['POST'])
def complete_booking(booking_id):
    """Complete a booking service."""
    try:
        booking = Booking.get_by_id(booking_id)
        if not booking:
            return jsonify({
                'success': False,
                'error': 'Booking not found'
            }), 404
        
        booking.complete_service()
        
        # Update member's total spent
        member = booking.member
        member.total_spent += booking.final_price
        member.save()
        
        return jsonify({
            'success': True,
            'data': booking.to_dict(),
            'message': 'Service completed successfully'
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

@bp.route('/<int:booking_id>/cancel', methods=['POST'])
def cancel_booking(booking_id):
    """Cancel a booking."""
    try:
        booking = Booking.get_by_id(booking_id)
        if not booking:
            return jsonify({
                'success': False,
                'error': 'Booking not found'
            }), 404
        
        data = request.get_json() or {}
        reason = data.get('reason')
        fee = data.get('cancellation_fee', 0)
        
        booking.cancel(reason=reason, fee=fee)
        
        return jsonify({
            'success': True,
            'data': booking.to_dict(),
            'message': 'Booking cancelled successfully'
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

@bp.route('/<int:booking_id>/no-show', methods=['POST'])
def mark_no_show(booking_id):
    """Mark a booking as no-show."""
    try:
        booking = Booking.get_by_id(booking_id)
        if not booking:
            return jsonify({
                'success': False,
                'error': 'Booking not found'
            }), 404
        
        booking.mark_no_show()
        
        return jsonify({
            'success': True,
            'data': booking.to_dict(),
            'message': 'Booking marked as no-show'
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

@bp.route('/availability', methods=['GET'])
def get_availability():
    """
    Get available time slots for booking.
    Query parameters:
    - employee_id: Employee ID (required)
    - date: Date to check availability (YYYY-MM-DD) (required)
    - service_id: Service ID to check duration
    """
    try:
        employee_id = request.args.get('employee_id', type=int)
        date_str = request.args.get('date')
        service_id = request.args.get('service_id', type=int)
        
        if not employee_id or not date_str:
            return jsonify({
                'success': False,
                'error': 'employee_id and date are required'
            }), 400
        
        appointment_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        
        # Get employee
        employee = Employee.get_by_id(employee_id)
        if not employee:
            return jsonify({
                'success': False,
                'error': 'Employee not found'
            }), 404
        
        # Get service duration if provided
        service_duration = 60  # Default 1 hour
        if service_id:
            service = Service.get_by_id(service_id)
            if service:
                service_duration = service.duration_minutes
        
        # Get employee's schedule for the day
        day_of_week = appointment_date.strftime('%A')
        schedule = Schedule.query.filter(
            and_(
                Schedule.employee_id == employee_id,
                Schedule.day_of_week == day_of_week,
                Schedule.is_active == True
            )
        ).first()
        
        if not schedule:
            return jsonify({
                'success': True,
                'data': [],
                'message': 'No schedule found for this day'
            }), 200
        
        # Get existing bookings for the day
        existing_bookings = Booking.query.filter(
            and_(
                Booking.employee_id == employee_id,
                Booking.appointment_date == appointment_date,
                Booking.status.in_(['scheduled', 'confirmed', 'in_progress'])
            )
        ).order_by(Booking.appointment_time).all()
        
        # Generate available time slots
        available_slots = []
        current_time = schedule.start_time
        
        while current_time < schedule.end_time:
            # Check if this time slot is available
            slot_end_time = time(
                (current_time.hour * 60 + current_time.minute + service_duration) // 60 % 24,
                (current_time.hour * 60 + current_time.minute + service_duration) % 60
            )
            
            # Check if slot extends beyond working hours
            if slot_end_time > schedule.end_time:
                break
            
            # Check for conflicts with existing bookings
            conflict = False
            for booking in existing_bookings:
                booking_end_time = time(
                    (booking.appointment_time.hour * 60 + booking.appointment_time.minute + booking.duration_minutes) // 60 % 24,
                    (booking.appointment_time.hour * 60 + booking.appointment_time.minute + booking.duration_minutes) % 60
                )
                
                # Check for time overlap
                if (current_time < booking_end_time and slot_end_time > booking.appointment_time):
                    conflict = True
                    break
            
            if not conflict:
                available_slots.append({
                    'time': current_time.strftime('%H:%M'),
                    'duration_minutes': service_duration,
                    'available': True
                })
            
            # Move to next slot (30-minute intervals)
            current_time = time(
                (current_time.hour * 60 + current_time.minute + 30) // 60 % 24,
                (current_time.hour * 60 + current_time.minute + 30) % 60
            )
        
        return jsonify({
            'success': True,
            'data': available_slots,
            'count': len(available_slots)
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
