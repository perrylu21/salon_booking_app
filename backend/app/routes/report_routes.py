"""
Report API routes.
Handles sales reports, analytics, and dashboard data.
"""

from flask import Blueprint, request, jsonify
from app.models import db, Booking, Member, Employee, Service, Transaction
from datetime import datetime, date, timedelta
from sqlalchemy import func, and_, or_
from decimal import Decimal

bp = Blueprint('reports', __name__)

@bp.route('/dashboard', methods=['GET'])
def get_dashboard_data():
    """Get dashboard summary data."""
    try:
        # Get date range parameters
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        if not start_date:
            start_date = (date.today() - timedelta(days=30)).strftime('%Y-%m-%d')
        if not end_date:
            end_date = date.today().strftime('%Y-%m-%d')
        
        start_date_obj = datetime.strptime(start_date, '%Y-%m-%d').date()
        end_date_obj = datetime.strptime(end_date, '%Y-%m-%d').date()
        
        # Total revenue
        total_revenue = db.session.query(func.sum(Booking.final_price)).filter(
            and_(
                Booking.appointment_date >= start_date_obj,
                Booking.appointment_date <= end_date_obj,
                Booking.status == 'completed'
            )
        ).scalar() or 0
        
        # Total bookings
        total_bookings = Booking.query.filter(
            and_(
                Booking.appointment_date >= start_date_obj,
                Booking.appointment_date <= end_date_obj
            )
        ).count()
        
        # Completed bookings
        completed_bookings = Booking.query.filter(
            and_(
                Booking.appointment_date >= start_date_obj,
                Booking.appointment_date <= end_date_obj,
                Booking.status == 'completed'
            )
        ).count()
        
        # Cancelled bookings
        cancelled_bookings = Booking.query.filter(
            and_(
                Booking.appointment_date >= start_date_obj,
                Booking.appointment_date <= end_date_obj,
                Booking.status.in_(['cancelled', 'no_show'])
            )
        ).count()
        
        # New members
        new_members = Member.query.filter(
            and_(
                Member.join_date >= start_date_obj,
                Member.join_date <= end_date_obj
            )
        ).count()
        
        # Active members (members with bookings in the period)
        active_members = db.session.query(func.count(func.distinct(Booking.member_id))).filter(
            and_(
                Booking.appointment_date >= start_date_obj,
                Booking.appointment_date <= end_date_obj
            )
        ).scalar() or 0
        
        # Average booking value
        avg_booking_value = 0
        if completed_bookings > 0:
            avg_booking_value = float(total_revenue) / completed_bookings
        
        # Conversion rate (completed / total)
        conversion_rate = 0
        if total_bookings > 0:
            conversion_rate = (completed_bookings / total_bookings) * 100
        
        return jsonify({
            'success': True,
            'data': {
                'period': {
                    'start_date': start_date,
                    'end_date': end_date
                },
                'revenue': {
                    'total': float(total_revenue),
                    'average_booking_value': round(avg_booking_value, 2)
                },
                'bookings': {
                    'total': total_bookings,
                    'completed': completed_bookings,
                    'cancelled': cancelled_bookings,
                    'conversion_rate': round(conversion_rate, 2)
                },
                'members': {
                    'new': new_members,
                    'active': active_members
                }
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@bp.route('/revenue', methods=['GET'])
def get_revenue_report():
    """Get revenue report with breakdown by service and time period."""
    try:
        # Get parameters
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        group_by = request.args.get('group_by', 'day')  # day, week, month
        service_id = request.args.get('service_id', type=int)
        
        if not start_date:
            start_date = (date.today() - timedelta(days=30)).strftime('%Y-%m-%d')
        if not end_date:
            end_date = date.today().strftime('%Y-%m-%d')
        
        start_date_obj = datetime.strptime(start_date, '%Y-%m-%d').date()
        end_date_obj = datetime.strptime(end_date, '%Y-%m-%d').date()
        
        # Build base query
        query = db.session.query(
            Booking.appointment_date,
            Service.name.label('service_name'),
            func.sum(Booking.final_price).label('revenue'),
            func.count(Booking.id).label('booking_count')
        ).join(Service).filter(
            and_(
                Booking.appointment_date >= start_date_obj,
                Booking.appointment_date <= end_date_obj,
                Booking.status == 'completed'
            )
        )
        
        # Filter by service if specified
        if service_id:
            query = query.filter(Booking.service_id == service_id)
        
        # Group by date and service
        query = query.group_by(Booking.appointment_date, Service.name)
        query = query.order_by(Booking.appointment_date)
        
        results = query.all()
        
        # Format results
        revenue_data = []
        for result in results:
            revenue_data.append({
                'date': result.appointment_date.strftime('%Y-%m-%d'),
                'service_name': result.service_name,
                'revenue': float(result.revenue),
                'booking_count': result.booking_count
            })
        
        # Calculate totals
        total_revenue = sum(item['revenue'] for item in revenue_data)
        total_bookings = sum(item['booking_count'] for item in revenue_data)
        
        return jsonify({
            'success': True,
            'data': {
                'period': {
                    'start_date': start_date,
                    'end_date': end_date
                },
                'revenue_data': revenue_data,
                'totals': {
                    'revenue': round(total_revenue, 2),
                    'bookings': total_bookings
                }
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@bp.route('/services', methods=['GET'])
def get_service_report():
    """Get service performance report."""
    try:
        # Get parameters
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        if not start_date:
            start_date = (date.today() - timedelta(days=30)).strftime('%Y-%m-%d')
        if not end_date:
            end_date = date.today().strftime('%Y-%m-%d')
        
        start_date_obj = datetime.strptime(start_date, '%Y-%m-%d').date()
        end_date_obj = datetime.strptime(end_date, '%Y-%m-%d').date()
        
        # Get service performance data
        service_data = db.session.query(
            Service.id,
            Service.name,
            Service.price,
            func.sum(Booking.final_price).label('total_revenue'),
            func.count(Booking.id).label('booking_count'),
            func.avg(Booking.final_price).label('avg_booking_value')
        ).join(Booking).filter(
            and_(
                Booking.appointment_date >= start_date_obj,
                Booking.appointment_date <= end_date_obj,
                Booking.status == 'completed'
            )
        ).group_by(Service.id, Service.name, Service.price).all()
        
        # Format results
        services = []
        for service in service_data:
            services.append({
                'service_id': service.id,
                'service_name': service.name,
                'service_price': float(service.price),
                'total_revenue': float(service.total_revenue or 0),
                'booking_count': service.booking_count,
                'avg_booking_value': float(service.avg_booking_value or 0)
            })
        
        # Sort by revenue descending
        services.sort(key=lambda x: x['total_revenue'], reverse=True)
        
        return jsonify({
            'success': True,
            'data': {
                'period': {
                    'start_date': start_date,
                    'end_date': end_date
                },
                'services': services
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@bp.route('/employees', methods=['GET'])
def get_employee_report():
    """Get employee performance report."""
    try:
        # Get parameters
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        if not start_date:
            start_date = (date.today() - timedelta(days=30)).strftime('%Y-%m-%d')
        if not end_date:
            end_date = date.today().strftime('%Y-%m-%d')
        
        start_date_obj = datetime.strptime(start_date, '%Y-%m-%d').date()
        end_date_obj = datetime.strptime(end_date, '%Y-%m-%d').date()
        
        # Get employee performance data
        employee_data = db.session.query(
            Employee.id,
            Employee.name,
            Employee.role,
            func.sum(Booking.final_price).label('total_revenue'),
            func.count(Booking.id).label('booking_count'),
            func.avg(Booking.final_price).label('avg_booking_value')
        ).join(Booking).filter(
            and_(
                Booking.appointment_date >= start_date_obj,
                Booking.appointment_date <= end_date_obj,
                Booking.status == 'completed'
            )
        ).group_by(Employee.id, Employee.name, Employee.role).all()
        
        # Format results
        employees = []
        for employee in employee_data:
            employees.append({
                'employee_id': employee.id,
                'employee_name': employee.name,
                'role': employee.role,
                'total_revenue': float(employee.total_revenue or 0),
                'booking_count': employee.booking_count,
                'avg_booking_value': float(employee.avg_booking_value or 0)
            })
        
        # Sort by revenue descending
        employees.sort(key=lambda x: x['total_revenue'], reverse=True)
        
        return jsonify({
            'success': True,
            'data': {
                'period': {
                    'start_date': start_date,
                    'end_date': end_date
                },
                'employees': employees
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@bp.route('/members', methods=['GET'])
def get_member_report():
    """Get member analytics report."""
    try:
        # Get parameters
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        if not start_date:
            start_date = (date.today() - timedelta(days=30)).strftime('%Y-%m-%d')
        if not end_date:
            end_date = date.today().strftime('%Y-%m-%d')
        
        start_date_obj = datetime.strptime(start_date, '%Y-%m-%d').date()
        end_date_obj = datetime.strptime(end_date, '%Y-%m-%d').date()
        
        # Get member statistics
        total_members = Member.query.count()
        active_members = db.session.query(func.count(func.distinct(Booking.member_id))).filter(
            and_(
                Booking.appointment_date >= start_date_obj,
                Booking.appointment_date <= end_date_obj
            )
        ).scalar() or 0
        
        new_members = Member.query.filter(
            and_(
                Member.join_date >= start_date_obj,
                Member.join_date <= end_date_obj
            )
        ).count()
        
        # Get top spending members
        top_members = db.session.query(
            Member.id,
            Member.name,
            Member.phone,
            Member.membership_level,
            func.sum(Booking.final_price).label('total_spent'),
            func.count(Booking.id).label('booking_count')
        ).join(Booking).filter(
            and_(
                Booking.appointment_date >= start_date_obj,
                Booking.appointment_date <= end_date_obj,
                Booking.status == 'completed'
            )
        ).group_by(Member.id, Member.name, Member.phone, Member.membership_level)\
        .order_by(func.sum(Booking.final_price).desc()).limit(10).all()
        
        # Format top members
        top_members_list = []
        for member in top_members:
            top_members_list.append({
                'member_id': member.id,
                'name': member.name,
                'phone': member.phone,
                'membership_level': member.membership_level,
                'total_spent': float(member.total_spent or 0),
                'booking_count': member.booking_count
            })
        
        # Get membership level distribution
        membership_distribution = db.session.query(
            Member.membership_level,
            func.count(Member.id).label('count')
        ).group_by(Member.membership_level).all()
        
        membership_data = {}
        for level, count in membership_distribution:
            membership_data[level] = count
        
        return jsonify({
            'success': True,
            'data': {
                'period': {
                    'start_date': start_date,
                    'end_date': end_date
                },
                'statistics': {
                    'total_members': total_members,
                    'active_members': active_members,
                    'new_members': new_members,
                    'activity_rate': round((active_members / total_members * 100) if total_members > 0 else 0, 2)
                },
                'top_members': top_members_list,
                'membership_distribution': membership_data
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@bp.route('/export/csv', methods=['GET'])
def export_csv():
    """Export data to CSV format."""
    try:
        # Get parameters
        report_type = request.args.get('type', 'bookings')  # bookings, revenue, services, employees, members
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        if not start_date:
            start_date = (date.today() - timedelta(days=30)).strftime('%Y-%m-%d')
        if not end_date:
            end_date = date.today().strftime('%Y-%m-%d')
        
        start_date_obj = datetime.strptime(start_date, '%Y-%m-%d').date()
        end_date_obj = datetime.strptime(end_date, '%Y-%m-%d').date()
        
        # Generate CSV data based on report type
        if report_type == 'bookings':
            bookings = Booking.query.filter(
                and_(
                    Booking.appointment_date >= start_date_obj,
                    Booking.appointment_date <= end_date_obj
                )
            ).all()
            
            csv_data = []
            csv_data.append(['Date', 'Time', 'Member', 'Phone', 'Employee', 'Service', 'Status', 'Price'])
            
            for booking in bookings:
                csv_data.append([
                    booking.appointment_date.strftime('%Y-%m-%d'),
                    booking.appointment_time.strftime('%H:%M'),
                    booking.member.name if booking.member else '',
                    booking.member.phone if booking.member else '',
                    booking.employee.name if booking.employee else '',
                    booking.service.name if booking.service else '',
                    booking.status,
                    str(booking.final_price)
                ])
        
        elif report_type == 'revenue':
            # Revenue by day
            revenue_data = db.session.query(
                Booking.appointment_date,
                func.sum(Booking.final_price).label('daily_revenue'),
                func.count(Booking.id).label('booking_count')
            ).filter(
                and_(
                    Booking.appointment_date >= start_date_obj,
                    Booking.appointment_date <= end_date_obj,
                    Booking.status == 'completed'
                )
            ).group_by(Booking.appointment_date).order_by(Booking.appointment_date).all()
            
            csv_data = []
            csv_data.append(['Date', 'Revenue', 'Booking Count'])
            
            for data in revenue_data:
                csv_data.append([
                    data.appointment_date.strftime('%Y-%m-%d'),
                    str(data.daily_revenue),
                    str(data.booking_count)
                ])
        
        else:
            return jsonify({
                'success': False,
                'error': 'Invalid report type'
            }), 400
        
        # Convert to CSV string
        csv_string = '\n'.join([','.join(row) for row in csv_data])
        
        return jsonify({
            'success': True,
            'data': {
                'csv_content': csv_string,
                'filename': f'{report_type}_report_{start_date}_to_{end_date}.csv'
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
