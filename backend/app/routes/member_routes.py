"""
Member API routes.
Handles customer/member management, wallet operations, and tagging.
"""

from flask import Blueprint, request, jsonify
from app.models import db, Member, Tag, MemberTag, Transaction, Voucher
from sqlalchemy import or_, and_

bp = Blueprint('members', __name__)

@bp.route('/', methods=['GET'])
def get_members():
    """
    Get all members with optional filtering and search.
    Query parameters:
    - search: Search by name or phone
    - membership_level: Filter by membership level
    - tag: Filter by tag name
    - is_active: Filter by active status
    """
    try:
        # Get query parameters
        search = request.args.get('search')
        membership_level = request.args.get('membership_level')
        tag_name = request.args.get('tag')
        is_active = request.args.get('is_active')
        
        # Build query
        query = Member.query
        
        # Apply filters
        if search:
            query = query.filter(
                or_(
                    Member.name.ilike(f'%{search}%'),
                    Member.phone.ilike(f'%{search}%')
                )
            )
        if membership_level:
            query = query.filter(Member.membership_level == membership_level)
        if is_active is not None:
            query = query.filter(Member.is_active == (is_active.lower() == 'true'))
        if tag_name:
            query = query.join(MemberTag).join(Tag).filter(Tag.name == tag_name)
        
        # Execute query
        members = query.order_by(Member.name).all()
        
        # Convert to dictionary format
        result = []
        for member in members:
            member_data = member.to_dict()
            # Get member tags
            member_data['tags'] = [mt.tag.to_dict() for mt in member.member_tags]
            result.append(member_data)
        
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

@bp.route('/<int:member_id>', methods=['GET'])
def get_member(member_id):
    """Get a specific member by ID."""
    try:
        member = Member.get_by_id(member_id)
        if not member:
            return jsonify({
                'success': False,
                'error': 'Member not found'
            }), 404
        
        member_data = member.to_dict()
        member_data['tags'] = [mt.tag.to_dict() for mt in member.member_tags]
        
        return jsonify({
            'success': True,
            'data': member_data
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@bp.route('/', methods=['POST'])
def create_member():
    """Create a new member."""
    try:
        data = request.get_json()
        
        # Validate required fields
        if 'name' not in data or 'phone' not in data:
            return jsonify({
                'success': False,
                'error': 'Name and phone are required'
            }), 400
        
        # Check if phone already exists
        existing_member = Member.query.filter_by(phone=data['phone']).first()
        if existing_member:
            return jsonify({
                'success': False,
                'error': 'Phone number already exists'
            }), 409
        
        # Create member
        member = Member(
            name=data['name'],
            phone=data['phone'],
            email=data.get('email'),
            birthday=datetime.strptime(data['birthday'], '%Y-%m-%d').date() if data.get('birthday') else None,
            gender=data.get('gender'),
            membership_level=data.get('membership_level', 'Bronze'),
            notes=data.get('notes', '')
        )
        
        member.save()
        
        # Add initial stored value if provided
        if data.get('initial_stored_value', 0) > 0:
            member.add_stored_value(
                data['initial_stored_value'],
                "Initial stored value"
            )
        
        # Add initial loyalty points if provided
        if data.get('initial_loyalty_points', 0) > 0:
            member.add_loyalty_points(
                data['initial_loyalty_points'],
                "Initial loyalty points"
            )
        
        member_data = member.to_dict()
        member_data['tags'] = []
        
        return jsonify({
            'success': True,
            'data': member_data,
            'message': 'Member created successfully'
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

@bp.route('/<int:member_id>', methods=['PUT'])
def update_member(member_id):
    """Update an existing member."""
    try:
        member = Member.get_by_id(member_id)
        if not member:
            return jsonify({
                'success': False,
                'error': 'Member not found'
            }), 404
        
        data = request.get_json()
        
        # Update allowed fields
        if 'name' in data:
            member.name = data['name']
        if 'phone' in data:
            # Check if new phone already exists
            existing_member = Member.query.filter(
                and_(Member.phone == data['phone'], Member.id != member_id)
            ).first()
            if existing_member:
                return jsonify({
                    'success': False,
                    'error': 'Phone number already exists'
                }), 409
            member.phone = data['phone']
        if 'email' in data:
            member.email = data['email']
        if 'birthday' in data:
            member.birthday = datetime.strptime(data['birthday'], '%Y-%m-%d').date() if data['birthday'] else None
        if 'gender' in data:
            member.gender = data['gender']
        if 'membership_level' in data:
            member.membership_level = data['membership_level']
        if 'notes' in data:
            member.notes = data['notes']
        if 'is_active' in data:
            member.is_active = data['is_active']
        
        member.save()
        
        member_data = member.to_dict()
        member_data['tags'] = [mt.tag.to_dict() for mt in member.member_tags]
        
        return jsonify({
            'success': True,
            'data': member_data,
            'message': 'Member updated successfully'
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

@bp.route('/<int:member_id>/stored-value', methods=['POST'])
def add_stored_value(member_id):
    """Add stored value to member's wallet."""
    try:
        member = Member.get_by_id(member_id)
        if not member:
            return jsonify({
                'success': False,
                'error': 'Member not found'
            }), 404
        
        data = request.get_json()
        amount = data.get('amount', 0)
        description = data.get('description', 'Stored value added')
        
        if amount <= 0:
            return jsonify({
                'success': False,
                'error': 'Amount must be positive'
            }), 400
        
        member.add_stored_value(amount, description)
        
        return jsonify({
            'success': True,
            'data': member.to_dict(),
            'message': f'Added ${amount} to stored value'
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

@bp.route('/<int:member_id>/loyalty-points', methods=['POST'])
def add_loyalty_points(member_id):
    """Add loyalty points to member's account."""
    try:
        member = Member.get_by_id(member_id)
        if not member:
            return jsonify({
                'success': False,
                'error': 'Member not found'
            }), 404
        
        data = request.get_json()
        points = data.get('points', 0)
        description = data.get('description', 'Loyalty points earned')
        
        if points <= 0:
            return jsonify({
                'success': False,
                'error': 'Points must be positive'
            }), 400
        
        member.add_loyalty_points(points, description)
        
        return jsonify({
            'success': True,
            'data': member.to_dict(),
            'message': f'Added {points} loyalty points'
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

@bp.route('/<int:member_id>/transactions', methods=['GET'])
def get_member_transactions(member_id):
    """Get member's transaction history."""
    try:
        member = Member.get_by_id(member_id)
        if not member:
            return jsonify({
                'success': False,
                'error': 'Member not found'
            }), 404
        
        transactions = Transaction.query.filter_by(member_id=member_id)\
            .order_by(Transaction.created_at.desc()).all()
        
        result = [transaction.to_dict() for transaction in transactions]
        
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

@bp.route('/<int:member_id>/tags', methods=['POST'])
def add_member_tag(member_id):
    """Add a tag to a member."""
    try:
        member = Member.get_by_id(member_id)
        if not member:
            return jsonify({
                'success': False,
                'error': 'Member not found'
            }), 404
        
        data = request.get_json()
        tag_name = data.get('tag_name')
        assigned_by = data.get('assigned_by', 'System')
        
        if not tag_name:
            return jsonify({
                'success': False,
                'error': 'Tag name is required'
            }), 400
        
        # Get or create tag
        tag = Tag.query.filter_by(name=tag_name).first()
        if not tag:
            tag = Tag(
                name=tag_name,
                description=data.get('tag_description', ''),
                color=data.get('tag_color', '#3B82F6')
            )
            tag.save()
        
        # Check if member already has this tag
        existing_member_tag = MemberTag.query.filter(
            and_(MemberTag.member_id == member_id, MemberTag.tag_id == tag.id)
        ).first()
        
        if existing_member_tag:
            return jsonify({
                'success': False,
                'error': 'Member already has this tag'
            }), 409
        
        # Create member tag
        member_tag = MemberTag(
            member_id=member_id,
            tag_id=tag.id,
            assigned_by=assigned_by
        )
        member_tag.save()
        
        return jsonify({
            'success': True,
            'data': member_tag.to_dict(),
            'message': f'Tag "{tag_name}" added to member'
        }), 201
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@bp.route('/<int:member_id>/tags/<int:tag_id>', methods=['DELETE'])
def remove_member_tag(member_id, tag_id):
    """Remove a tag from a member."""
    try:
        member_tag = MemberTag.query.filter(
            and_(MemberTag.member_id == member_id, MemberTag.tag_id == tag_id)
        ).first()
        
        if not member_tag:
            return jsonify({
                'success': False,
                'error': 'Member tag not found'
            }), 404
        
        member_tag.delete()
        
        return jsonify({
            'success': True,
            'message': 'Tag removed from member'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@bp.route('/tags', methods=['GET'])
def get_tags():
    """Get all available tags."""
    try:
        tags = Tag.query.filter_by(is_active=True).order_by(Tag.name).all()
        result = [tag.to_dict() for tag in tags]
        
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

@bp.route('/tags', methods=['POST'])
def create_tag():
    """Create a new tag."""
    try:
        data = request.get_json()
        
        if 'name' not in data:
            return jsonify({
                'success': False,
                'error': 'Tag name is required'
            }), 400
        
        # Check if tag already exists
        existing_tag = Tag.query.filter_by(name=data['name']).first()
        if existing_tag:
            return jsonify({
                'success': False,
                'error': 'Tag already exists'
            }), 409
        
        tag = Tag(
            name=data['name'],
            description=data.get('description', ''),
            color=data.get('color', '#3B82F6')
        )
        tag.save()
        
        return jsonify({
            'success': True,
            'data': tag.to_dict(),
            'message': 'Tag created successfully'
        }), 201
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
