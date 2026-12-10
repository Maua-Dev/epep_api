from src.shared.domain.entities.user import User

class LoginViewModel:

    def __init__(self, access_token: str, user: User) -> None:
        self.access_token = access_token
        self.user = user
        self.message = 'Login successful'

    def to_dict(self):
        return {
            'access_token': self.access_token,
            'user': {
                'name': self.user.name,
                'role': self.user.role
            },
            'message': self.message
        }