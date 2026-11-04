from uuid import UUID
from src.shared.infra.external.observability.observability_aws import ObservabilityAWS
from .login_usecase import LoginUsecase
from src.shared.helpers.errors.controller_errors import MissingParameters, WrongTypeParameter
from src.shared.helpers.errors.domain_errors import EntityError
from src.shared.helpers.errors.usecase_errors import NoItemsFound, InvalidJwtFormat, EnvVarNotFound
from src.shared.helpers.external_interfaces.external_interface import IRequest, IResponse
from src.shared.helpers.external_interfaces.http_codes import OK, NotFound, BadRequest, InternalServerError


class LoginController:

    def __init__(self, usecase: LoginUsecase, observability: ObservabilityAWS):
        self.usecase = usecase
        self.observability = observability

    def __call__(self, request: IRequest) -> IResponse:
        
        try:
            
            id_token = request.data.get("id_token")

            #TODO validações controller missing / wtp
            if id_token is None:
                MissingParameters('id_token')

            if not isinstance(id_token, str):
                raise WrongTypeParameter(
                    fieldName='id_token',
                    fieldTypeExpected='str',
                    fieldTypeReceived=id_token.__class__.__name__
                )
            
            access_token, refresh_token = self.usecase(
                id_token = id_token
            )
            
            #TODO fazer o viewmodel
            
            return OK(
                # passa o viewmodel em body:
                # passa o resfresh token usando o Set-Cookie (olhar no arquivo src.shared.helpers.external_interfaces.http_codes)
                # esse setcookie é uma chave pra ja setar esse retorno como um cookie no navegador do cara
                # HttpOnly; Secure; SameSite=Strict; Path=/; Max-Age=604800
            )
            
        except NoItemsFound as err:
            self.observability.log_exception(message=err.message)
            return NotFound(body=err.message)

        except MissingParameters as err:
            self.observability.log_exception(message=err.message)
            return BadRequest(body=err.message)

        except WrongTypeParameter as err:
            self.observability.log_exception(message=err.message)
            return BadRequest(body=err.message)

        except EntityError as err:
            self.observability.log_exception(message=err.message)
            return BadRequest(body=err.message)

        except InvalidJwtFormat as err:
            self.observability.log_exception(message=err.message)
            return BadRequest(body=err.message)

        except EnvVarNotFound as err:
            self.observability.log_exception(message=err.message)
            return InternalServerError(body=err.message)

        except Exception as err:
            self.observability.log_exception(message=err.args[0])
            return InternalServerError(body=err.args[0])
