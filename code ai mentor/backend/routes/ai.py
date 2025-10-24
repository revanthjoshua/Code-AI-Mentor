from flask import Blueprint, request, jsonify, session
from utils.ai_helper import GeminiAI

ai_bp = Blueprint('ai', __name__)

conversations = {}

def require_auth(f):
    from functools import wraps
    
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_email' not in session or not session.get('logged_in'):
            return jsonify({'success': False, 'message': 'Authentication required'}), 401
        return f(*args, **kwargs)
    return decorated_function


@ai_bp.route('/api/analyze-code', methods=['POST'])
@require_auth
def analyze_code():
    try:
        data = request.get_json()
        code = data.get('code', '').strip()
        language = data.get('language', 'python')
        user_message = data.get('message', '').strip()
        request_final = data.get('request_final', False)
        
        if not code:
            return jsonify({'success': False, 'message': 'Code is required'}), 400
        
        user_email = session['user_email']
        
        if user_email not in conversations:
            conversations[user_email] = []
        
        gemini = GeminiAI()
        response = gemini.analyze_code(
            code=code,
            language=language,
            user_message=user_message,
            conversation_history=conversations[user_email],
            request_final=request_final
        )
        
        conversations[user_email].append({
            'type': 'user',
            'content': user_message if user_message else 'Initial code submission',
            'code': code
        })
        conversations[user_email].append({
            'type': 'ai',
            'content': response
        })
        
        if len(conversations[user_email]) > 40:
            conversations[user_email] = conversations[user_email][-40:]
        
        return jsonify({'success': True, 'response': response, 'is_final': request_final}), 200
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error analyzing code: {str(e)}'}), 500


@ai_bp.route('/api/reset-conversation', methods=['POST'])
@require_auth
def reset_conversation():
    try:
        user_email = session['user_email']
        conversations[user_email] = []
        return jsonify({'success': True, 'message': 'Conversation reset successfully'}), 200
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error resetting conversation: {str(e)}'}), 500