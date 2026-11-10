import pytest
import base64
from src.modules.login.app.login_usecase import LoginUsecase, InvalidJwtFormat
from src.shared.helpers.errors.usecase_errors import NoItemsFound
from src.shared.infra.repositories.user_repository_mock import UserRepositoryMock
from src.shared.infra.external.observability.observability_mock import ObservabilityMock
from unittest.mock import patch


@pytest.fixture
def login_usecase():
    repo = UserRepositoryMock()
    observability = ObservabilityMock(module_name='login_name')
    return LoginUsecase(repo=repo, observability=observability)



class Test_LoginUsecase:

    def test_login(self, login_usecase, monkeypatch):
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

            access_token, refresh_token, user = login_usecase(token)

        assert user.name == 'Igor'
        assert user.role == 'admin'

        assert access_token
        assert refresh_token


    def test_login_user_not_found(self, login_usecase, monkeypatch):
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

        with pytest.raises(NoItemsFound):
            with patch(
                'src.modules.login.app.login_usecase.google_id_token.verify_oauth2_token',
                return_value=google_payload
            ), patch(
                'src.modules.login.app.login_usecase.boto3.client'
            ) as kms_client:

                kms_client.return_value.sign.return_value = {
                    "Signature": b"fake-signature"
                }

                access_token, refresh_token, user = login_usecase(token)

            assert user.name == 'Igor'
            assert user.role == 'admin'

            assert access_token
            assert refresh_token
        
    
    def test_login_token_invalid(self, login_usecase, monkeypatch):
        user_id = '5b20bcf8-f467-4569-83f2-1744534c162a'

        monkeypatch.setenv("GOOGLE_CLIENT_ID", "test-client-id")
        monkeypatch.setenv(
            "LOGIN_KMS_SIGN_KEY_ARN",
            "arn:aws:kms:sa-east-1:123456789012:key/test-key"
        )



        with pytest.raises(InvalidJwtFormat):
            with patch(
                'src.modules.login.app.login_usecase.boto3.client'
            ) as kms_client:

                kms_client.return_value.sign.return_value = {
                    "Signature": b"fake-signature"
                }

                access_token, refresh_token, user = login_usecase('teste-para-dar-erro')