import pytest
import base64
from unittest.mock import patch
from src.modules.login.app.login_controller import LoginController
from src.modules.login.app.login_usecase import LoginUsecase
from src.shared.helpers.external_interfaces.http_codes import NotFound
from src.shared.helpers.external_interfaces.http_models import HttpRequest
from src.shared.infra.repositories.user_repository_mock import UserRepositoryMock
from src.shared.infra.external.observability.observability_mock import ObservabilityMock

@pytest.fixture
def controller():
    repo = UserRepositoryMock()
    observability = ObservabilityMock(module_name='login')
    usecase = LoginUsecase(repo=repo, observability=observability)
    return LoginController(usecase=usecase, observability=observability)


class Test_LoginController:


    def test_login_controller(self, monkeypatch, controller):
        user_id = '5b20bcf8-f467-4569-83f2-1744534c162a'
        
        monkeypatch.setenv("GOOGLE_CLIENT_ID", "test-client-id")
        monkeypatch.setenv(
            "LOGIN_KMS_SIGN_KEY_ARN",
            "arn:aws:kms:sa-east-1:123456789012:key/test-key"
        )
        
        google_payload = {
            'sub': user_id,
            'email': "test@gmail.com",
            "name": "Teste"
        }
        
        signature = base64.urlsafe_b64encode(
            b'fake-signature'
        ).rstrip(b'=').decode('ascii')
        
        token = (
            "eyJhbGciOiJSUzI1NiJ9."
            "eyJzdWIiOiIxMjM0In0."
            f'{signature}'
        )
        
        with patch(
            'src.modules.login.app.login_usecase.google_id_token.verify_oauth2_token',
            return_value=google_payload
        ), patch(
            'src.modules.login.app.login_usecase.boto3.client'
        ) as kms_client:
        
            kms_client.return_value.sign.return_value = {
                "Signature": b"fake-signature"
            }

            request = HttpRequest(
                body={
                    'id_token': token
                }
            )

        
            response = controller(request=request)
        
        print(response.data)
        assert isinstance(response.data, dict)
        assert response.data.get('user') == {'name': 'Igor', 'role': 'admin'}
        assert isinstance(response.data.get('access_token'), str)
        assert isinstance(response.data.get('Set-Cookie'), list)


    def test_login_token_google_invalid(self, controller, monkeypatch):

        user_id = '5b20bcf8-f467-4569-83f2-1744534c162b'

        monkeypatch.setenv("GOOGLE_CLIENT_ID", "test-client-id")
        monkeypatch.setenv(
            "LOGIN_KMS_SIGN_KEY_ARN",
            "arn:aws:kms:sa-east-1:123456789012:key/test-key"
        )
        
        google_payload = {
            'sub': user_id,
            'email': "test@gmail.com",
            "name": "Teste"
        }
        
        signature = base64.urlsafe_b64encode(
            b'fake-signature'
        ).rstrip(b'=').decode('ascii')
        
        token = (
            "eyJhbGciOiJSUzI1NiJ9."
            "eyJzdWIiOiIxMjM0In0."
            f'{signature}'
        )
        
        with patch(
            'src.modules.login.app.login_usecase.google_id_token.verify_oauth2_token',
            return_value=google_payload
        ), patch(
            'src.modules.login.app.login_usecase.boto3.client'
        ) as kms_client:
        
            kms_client.return_value.sign.return_value = {
                "Signature": b"fake-signature"
            }
        
            request = HttpRequest(
                body={
                    'id_token': token
                }
            )
        
        response = controller(request=request)
        
        assert response.data == {'body': 'Token de autenticação inválido'}
        