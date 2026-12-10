import pytest

from src.modules.login.app.login_viewmodel import LoginViewModel
from src.shared.domain.entities.user import User

class TestLoginViewmodel:

    def test_login_viewmodel(self):
        user = User(
            user_id = '55b71c9c-2641-41e6-917a-200f8696cf10',
            name = 'user',
            email = 'user@example.com',
        )

        response = LoginViewModel('access_token', user=user).to_dict()

        assert response.get('access_token') == 'access_token'
        assert response.get('user', {})['name'] == 'user'
        assert response.get('user', {})['role'] == 'user'