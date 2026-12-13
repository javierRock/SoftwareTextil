"""Serializers DRF para usuarios."""

from typing import ClassVar

from rest_framework import serializers

from apps.usuarios.infrastructure.models import RolModel, UsuarioModel


class RolSerializer(serializers.ModelSerializer):
    class Meta:
        model = RolModel
        fields: ClassVar[list[str]] = ["id", "nombre", "descripcion"]


class UsuarioSerializer(serializers.ModelSerializer):
    rol_nombre = serializers.CharField(source="rol.nombre", read_only=True)

    class Meta:
        model = UsuarioModel
        fields: ClassVar[list[str]] = [
            "id",
            "nombre",
            "email",
            "username",
            "estado",
            "rol",
            "rol_nombre",
            "fecha_creacion",
        ]


class RenovarTokenSerializer(serializers.Serializer):
    refresh = serializers.CharField(trim_whitespace=True)


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=120, trim_whitespace=True)
    password = serializers.CharField(
        max_length=128,
        write_only=True,
        trim_whitespace=False,
    )


class CrearUsuarioSerializer(serializers.Serializer):
    nombre = serializers.CharField(max_length=120)
    email = serializers.EmailField()
    rol_id = serializers.CharField()
    username = serializers.RegexField(
        r"^[a-zA-Z0-9._-]+$",
        max_length=120,
        error_messages={
            "invalid": "Usa solo letras, numeros, punto, guion o guion bajo."
        },
    )
    password = serializers.CharField(
        min_length=8,
        max_length=128,
        write_only=True,
        trim_whitespace=False,
    )


class RegistroSerializer(serializers.Serializer):
    nombre = serializers.CharField(max_length=120)
    email = serializers.EmailField()
    username = serializers.RegexField(
        r"^[a-zA-Z0-9._-]+$",
        max_length=120,
        error_messages={
            "invalid": "Usa solo letras, numeros, punto, guion o guion bajo."
        },
    )
    password = serializers.CharField(
        min_length=8,
        max_length=128,
        write_only=True,
        trim_whitespace=False,
    )


class PerfilSerializer(serializers.Serializer):
    nombre = serializers.CharField(max_length=120)
    email = serializers.EmailField(max_length=160)


class CambiarPasswordSerializer(serializers.Serializer):
    password_actual = serializers.CharField(
        max_length=128,
        write_only=True,
        trim_whitespace=False,
    )
    password_nuevo = serializers.CharField(
        min_length=8,
        max_length=128,
        write_only=True,
        trim_whitespace=False,
    )


class CrearRolSerializer(serializers.Serializer):
    nombre = serializers.CharField(max_length=120)
    descripcion = serializers.CharField(
        max_length=500,
        allow_blank=True,
        required=False,
    )


class SesionJWTSerializer(serializers.Serializer):
    """Respuesta de login: JWT de acceso (`token`/`access`) y de renovacion."""

    token = serializers.CharField(help_text="JWT de acceso (alias de access).")
    access = serializers.CharField(help_text="JWT de acceso, vence en 30 min.")
    refresh = serializers.CharField(help_text="JWT de renovacion, dura la sesion.")
    usuario_id = serializers.UUIDField()
    nombre = serializers.CharField()
    email = serializers.EmailField()
    rol = serializers.CharField()
    expira_en = serializers.DateTimeField(help_text="Fin de la sesion (8 h).")


class TokenRenovadoSerializer(serializers.Serializer):
    token = serializers.CharField()
    access = serializers.CharField()
    access_expira_en = serializers.DateTimeField()
    expira_en = serializers.DateTimeField()


class UsuarioRegistradoSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    nombre = serializers.CharField()
    email = serializers.EmailField()
    username = serializers.CharField()
    rol = serializers.CharField()
