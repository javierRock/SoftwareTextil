"""Autenticacion DRF basada en sesiones del modulo usuarios."""

from dataclasses import dataclass

from django.utils import timezone
from drf_spectacular.extensions import OpenApiAuthenticationExtension
from rest_framework import authentication, exceptions
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken

from apps.usuarios.infrastructure.models import SesionModel, UsuarioModel

CANTIDAD_PARTES_TOKEN = 2


def emitir_jwt(token_sesion: str) -> dict[str, str]:
    sesion_id = SesionModel.objects.values_list("id", flat=True).get(token=token_sesion)
    refresh = RefreshToken()
    refresh["sid"] = str(sesion_id)
    return {"access": str(refresh.access_token), "refresh": str(refresh)}


def renovar_acceso(refresh: str) -> str:
    token = _leer_jwt(refresh, RefreshToken)
    _validar_sesion(_sesiones_activas().filter(pk=token["sid"]).first())
    return str(token.access_token)


def _leer_jwt(token: str, clase: type[AccessToken] | type[RefreshToken]):
    try:
        verificado = clase(token)
        verificado["sid"]
    except (TokenError, KeyError) as error:
        raise exceptions.AuthenticationFailed("JWT invalido o expirado") from error
    return verificado


def _sesiones_activas():
    return SesionModel.objects.select_related("usuario", "usuario__rol").filter(
        estado="activa",
    )


def _validar_sesion(sesion: SesionModel | None) -> SesionModel:
    if sesion is None:
        raise exceptions.AuthenticationFailed("Token de sesion invalido")
    if sesion.fecha_expiracion <= timezone.now():
        sesion.estado = "expirada"
        sesion.save(update_fields=["estado"])
        raise exceptions.AuthenticationFailed("Token de sesion expirado")
    if sesion.usuario.estado != "activo":
        raise exceptions.AuthenticationFailed("El usuario esta inactivo")
    return sesion


@dataclass(frozen=True)
class UsuarioAutenticado:
    """Representa al usuario autenticado sin acoplarlo al modelo auth de Django."""

    id: str
    nombre: str
    username: str
    email: str
    rol: str
    is_authenticated: bool = True


class SesionTokenAuthentication(authentication.BaseAuthentication):
    keyword = "Bearer"

    def authenticate(self, request):
        token = self._obtener_token(request)
        if not token:
            return None

        sesiones = _sesiones_activas()
        if "." in token:
            access = _leer_jwt(token, AccessToken)
            sesion = _validar_sesion(sesiones.filter(pk=access["sid"]).first())
        else:
            sesion = _validar_sesion(sesiones.filter(token=token).first())

        usuario = self._crear_usuario_autenticado(sesion.usuario)
        return (usuario, sesion)

    def authenticate_header(self, _request) -> str:
        return self.keyword

    def _obtener_token(self, request) -> str:
        auth = authentication.get_authorization_header(request).split()
        if len(auth) == CANTIDAD_PARTES_TOKEN and auth[0].lower() in {
            b"bearer",
            b"token",
        }:
            try:
                return auth[1].decode("ascii")
            except UnicodeDecodeError as error:
                raise exceptions.AuthenticationFailed(
                    "Token de sesion invalido"
                ) from error
        return ""

    def _crear_usuario_autenticado(self, usuario: UsuarioModel) -> UsuarioAutenticado:
        return UsuarioAutenticado(
            id=str(usuario.id),
            nombre=usuario.nombre,
            username=usuario.username,
            email=usuario.email,
            rol=usuario.rol.nombre,
        )


class SesionTokenSchema(OpenApiAuthenticationExtension):
    target_class = SesionTokenAuthentication
    name = "bearerAuth"

    def get_security_definition(self, _auto_schema):
        return {"type": "http", "scheme": "bearer"}
