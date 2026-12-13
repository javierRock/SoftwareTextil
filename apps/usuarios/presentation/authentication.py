"""Autenticacion DRF con JWT del modulo usuarios."""

from dataclasses import dataclass

from django.utils import timezone
from drf_spectacular.extensions import OpenApiAuthenticationExtension
from rest_framework import authentication, exceptions

from apps.compartido.infrastructure.mapeo import uuid_valido
from apps.usuarios.domain.exceptions import TokenInvalidoError
from apps.usuarios.infrastructure.models import SesionModel, UsuarioModel
from apps.usuarios.infrastructure.tokens import (
    CLAIM_SESION,
    CLAIM_USUARIO,
    leer_token_acceso,
)

CANTIDAD_PARTES_TOKEN = 2


@dataclass(frozen=True)
class UsuarioAutenticado:
    """Representa al usuario autenticado sin acoplarlo al modelo auth de Django."""

    id: str
    nombre: str
    username: str
    email: str
    rol: str
    is_authenticated: bool = True


class JWTAutenticacion(authentication.BaseAuthentication):
    """Valida el JWT por su firma y usa la sesion solo como lista de revocacion.

    El token de acceso es autocontenido (usuario, sesion y rol firmados). La
    consulta a `sesiones` permite que logout y "cerrar otras sesiones" revoquen
    un token antes de que venza, y que un usuario desactivado pierda el acceso.
    """

    keyword = "Bearer"

    def authenticate(self, request):
        token = self._obtener_token(request)
        if not token:
            return None

        try:
            claims = leer_token_acceso(token)
        except TokenInvalidoError as exc:
            raise exceptions.AuthenticationFailed(str(exc)) from exc

        sesion = self._sesion_vigente(claims)
        if sesion.usuario.estado != "activo":
            raise exceptions.AuthenticationFailed("El usuario esta inactivo")

        return (self._crear_usuario_autenticado(sesion.usuario), sesion)

    def authenticate_header(self, _request) -> str:
        return self.keyword

    def _obtener_token(self, request) -> str:
        auth = authentication.get_authorization_header(request).decode("utf-8").split()
        if len(auth) == CANTIDAD_PARTES_TOKEN and auth[0] in {self.keyword, "Token"}:
            return auth[1].strip()
        return ""

    @staticmethod
    def _sesion_vigente(claims: dict) -> SesionModel:
        sesion_id = uuid_valido(claims[CLAIM_SESION])
        sesion = (
            SesionModel.objects.select_related("usuario", "usuario__rol")
            .filter(id=sesion_id, usuario_id=uuid_valido(claims[CLAIM_USUARIO]))
            .first()
            if sesion_id
            else None
        )
        if sesion is None or sesion.estado != "activa":
            raise exceptions.AuthenticationFailed("La sesion fue cerrada")

        if sesion.fecha_expiracion <= timezone.now():
            sesion.estado = "expirada"
            sesion.save(update_fields=["estado"])
            raise exceptions.AuthenticationFailed("La sesion expiro")
        return sesion

    @staticmethod
    def _crear_usuario_autenticado(usuario: UsuarioModel) -> UsuarioAutenticado:
        return UsuarioAutenticado(
            id=str(usuario.id),
            nombre=usuario.nombre,
            username=usuario.username,
            email=usuario.email,
            rol=usuario.rol.nombre,
        )


class JWTAutenticacionEsquema(OpenApiAuthenticationExtension):
    """Publica el esquema Bearer JWT en la documentacion OpenAPI."""

    target_class = "apps.usuarios.presentation.authentication.JWTAutenticacion"
    name = "jwtAuth"

    def get_security_definition(self, _auto_schema):
        return {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"}
