from controllers.data_manager import data_manager
from database.models import User, UserRole
from database.db_config import DATABASE_CONFIG

class AccountManager:
    def __init__(self):
        self.current_user = None
        self.current_role = None

    def login(self, username, password):
        """Authenticate user against SQLite database
        
        Returns:
            tuple: (success, message) where success is a boolean and message is a string
        """
        try:
            # Initialize database connection
            data_manager.initialize_qt_connection(username, password)
            
            # Check credentials against User table
            with data_manager.session_scope() as session:
                user = session.query(User).filter_by(username=username).first()
                
                if user and user.password_hash == password:  # Simple plain text password check
                    self.current_user = username
                    self.current_role = user.role
                    return True, "Login successful"
                else:
                    self._remove_existing_connections()
                    return False, "خطأ في اسم المستخدم أو كلمة المرور"
                
        except Exception as e:
            self._remove_existing_connections()
            return False, str(e)

    def _remove_existing_connections(self):
        """Clean up database connections"""
        data_manager.close()

    def logout(self):
        """Log out current user and clean up connections"""
        self._remove_existing_connections()
        self.current_user = None
        self.current_role = None

    def is_authenticated(self):
        """Check if a user is currently logged in"""
        return self.current_user is not None

    def is_superuser(self):
        """Check if current user is a superuser"""
        return self.current_role == UserRole.SUPERUSER

    def is_admin(self):
        """Check if current user is an admin"""
        return self.current_role == UserRole.ADMIN

    def is_normal_user(self):
        """Check if current user is a normal user (not admin/superuser)"""
        # Since we want all authenticated users to have full access, return False
        # This will allow access to user management for everyone
        return False

    def get_current_user(self):
        """Get current logged in username"""
        return self.current_user

    def get_current_role(self):
        """Get current user's role"""
        return self.current_role

    def can_update(self):
        """Check if current user can update records - any logged in user can update"""
        return self.is_authenticated()

    def can_delete(self):
        """Check if current user can delete records - any logged in user can delete"""
        return self.is_authenticated()

    def can_insert(self):
        """Check if current user can insert records - any logged in user can insert"""
        return self.is_authenticated()

    def can_read(self):
        """Check if current user can read records - any logged in user can read"""
        return self.is_authenticated()

    def get_current_password(self):
        """Get current user's password (for backup purposes)"""
        # This is a simple implementation - in production you'd want to handle this differently
        if self.current_user == 'admin':
            return '123'
        return None

account_manager = AccountManager()

