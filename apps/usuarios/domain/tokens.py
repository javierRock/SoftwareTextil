"""Puerto para emitir y leer los tokens de autenticacion."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime

from apps.usuarios.domain.usuario import Usuario


@dataclass(frozen=True)
class TokenEmitido:
    valor: str
    expira_en: datetime


class EmisorTokens(ABC):
    """Abstrae el formato del token para que la aplicacion no dependa de JWT."""

    @abstractmethod
    def emitir_acceso(self, usuario: Usuario, sesion_id: str) -> TokenEmitido:
        raise NotImplementedError

    @abstractmethod
    def emitir_renovacion(
        self,
        usuario: Usuario,
        sesion_id: str,
        expira_en: datetime,
    ) -> str:
        raise NotImplementedError

    @abstractmethod
    def sesion_de_renovacion(self, token: str) -> str:
        """Devuelve el id de sesion o lanza TokenInvalidoError."""
        raise NotImplementedError
