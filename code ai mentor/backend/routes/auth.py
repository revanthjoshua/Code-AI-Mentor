from flask import Blueprint, request, jsonify, session
from models.user import User

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/api/signup', methods=['POST'])
def signup():
    try:
        data = request.get_json()
        email = data.get('email', '').strip()
        password = data.get('password', '')
        
        if not email or not password:
            return jsonify({'success': False, 'message': 'Email and password required'}), 400
        
        if len(password) < 6:
            return jsonify({'success': False, 'message': 'Password must be at least 6 characters'}), 400
        
        user = User.create_user(email, password)
        
        if not user:
            return jsonify({'success': False, 'message': 'User already exists'}), 400
        
        return jsonify({'success': True, 'message': 'Signup successful! Please login.'}), 201
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Server error: {str(e)}'}), 500


@auth_bp.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        email = data.get('email', '').strip()
        password = data.get('password', '')
        
        if not email or not password:
            return jsonify({'success': False, 'message': 'Email and password required'}), 400
        
        if not User.verify_password(email, password):
            return jsonify({'success': False, 'message': 'Invalid email or password'}), 401
        
        session['user_email'] = email
        session['logged_in'] = True
        
        return jsonify({'success': True, 'message': 'Login successful', 'user': {'email': email}}), 200
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Server error: {str(e)}'}), 500


@auth_bp.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'success': True, 'message': 'Logged out successfully'}), 200


@auth_bp.route('/api/check-auth', methods=['GET'])
def check_auth():
    if 'user_email' in session and session.get('logged_in'):
        return jsonify({'authenticated': True, 'user': {'email': session['user_email']}}), 200
    return jsonify({'authenticated': False}), 200