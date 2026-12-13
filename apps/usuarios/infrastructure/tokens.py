"""Emisor de tokens JWT (djangorestframework-simplejwt) para el modulo usuarios."""

from datetime import UTC, datetime

from django.utils import timezone
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken

from apps.usuarios.domain.exceptions import TokenInvalidoError
from apps.usuarios.domain.tokens import EmisorTokens, TokenEmitido
from apps.usuarios.domain.usuario import Usuario

CLAIM_USUARIO = "usuario_id"
CLAIM_SESION = "sid"
CLAIM_ROL = "rol"


def _fecha_de_claim(segundos: int) -> datetime:
    return datetime.fromtimestamp(segundos, tz=UTC)


class EmisorTokensJWT(EmisorTokens):
    """Firma tokens sin estado; la sesion solo se consulta para revocarlos."""

    def emitir_acceso(self, usuario: Usuario, sesion_id: str) -> TokenEmitido:
        token = AccessToken()
        token[CLAIM_USUARIO] = usuario.id
        token[CLAIM_SESION] = sesion_id
        token[CLAIM_ROL] = usuario.rol.nombre
        return TokenEmitido(str(token), _fecha_de_claim(token["exp"]))

    def emitir_renovacion(
        self,
        usuario: Usuario,
        sesion_id: str,
        expira_en: datetime,
    ) -> str:
        token = RefreshToken()
        token[CLAIM_USUARIO] = usuario.id
        token[CLAIM_SESION] = sesion_id
        # La renovacion nunca sobrevive a la sesion que la origino.
        token.set_exp(lifetime=expira_en - timezone.now())
        return str(token)

    def sesion_de_renovacion(self, token: str) -> str:
        try:
            return str(RefreshToken(token)[CLAIM_SESION])
        except (TokenError, KeyError) as exc:
            raise TokenInvalidoError("Token de renovacion invalido o expirado") from exc


def leer_token_acceso(token: str) -> dict:
    """Valida firma, vencimiento y tipo del token de acceso y devuelve sus claims."""
    try:
        acceso = AccessToken(token)
        return {
            CLAIM_USUARIO: str(acceso[CLAIM_USUARIO]),
            CLAIM_SESION: str(acceso[CLAIM_SESION]),
        }
    except (TokenError, KeyError) as exc:
        raise TokenInvalidoError("Token de acceso invalido o expirado") from exc
