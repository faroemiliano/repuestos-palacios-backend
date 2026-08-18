from google.auth import exceptions as google_auth_exceptions
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token
import requests
import urllib3.util.connection

from app.core.config import settings

# En esta red local IPv6 no tiene salida hacia Google. Requests intenta cada
# dirección IPv6 antes de IPv4, dejando el login bloqueado durante minutos.
urllib3.util.connection.HAS_IPV6 = False


class GoogleCertificateRequest(google_requests.Request):
    """Solicitud de certificados de Google con tiempo de espera acotado."""

    def __init__(self) -> None:
        session = requests.Session()
        # Evita heredar configuraciones de proxy ajenas al servidor local.
        session.trust_env = False
        super().__init__(session=session)

    def __call__(self, url, method="GET", body=None, headers=None, timeout=10, **kwargs):
        return super().__call__(
            url,
            method=method,
            body=body,
            headers=headers,
            timeout=min(timeout or 10, 10),
            **kwargs,
        )


def verificar_credencial_google(credential: str) -> dict:
    try:
        return id_token.verify_oauth2_token(
            credential,
            GoogleCertificateRequest(),
            settings.GOOGLE_CLIENT_ID,
        )
    except google_auth_exceptions.GoogleAuthError as error:
        raise ValueError("No se pudo validar la credencial de Google. Intentá nuevamente.") from error
