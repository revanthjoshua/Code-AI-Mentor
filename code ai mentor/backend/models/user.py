from werkzeug.security import generate_password_hash, check_password_hash

class User:
    users_db = {}
    
    def __init__(self, email, password):
        self.email = email
        self.password_hash = generate_password_hash(password)
    
    @staticmethod
    def create_user(email, password):
        if email in User.users_db:
            return None
        
        user = User(email, password)
        User.users_db[email] = {
            'email': email,
            'password_hash': user.password_hash
        }
        return user
    
    @staticmethod
    def get_user(email):
        return User.users_db.get(email)
    
    @staticmethod
    def verify_password(email, password):
        user = User.get_user(email)
        if not user:
            return False
        return check_password_hash(user['password_hash'], password)