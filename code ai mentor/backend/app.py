from flask import Flask, render_template, session
import os

from config import Config
from routes.auth import auth_bp
from routes.ai import ai_bp

def create_app():
    app = Flask(
        __name__,
        template_folder='../frontend/templates',
        static_folder='../frontend/static'
    )

    app.config.from_object(Config)

    # Register Blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(ai_bp)

    # Routes
    @app.route('/')
    def index():
        if 'user_email' in session and session.get('logged_in'):
            return render_template('dashboard.html')
        return render_template('auth.html')

    @app.route('/dashboard')
    def dashboard():
        if 'user_email' not in session or not session.get('logged_in'):
            return render_template('auth.html')
        return render_template('dashboard.html')

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=True)
