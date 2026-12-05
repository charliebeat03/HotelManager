import pytest
from pydantic import ValidationError

from app.schemas.clients import ClientCreate


def valid_person_payload():
    return {
        "tipo_cliente": "PERSONA",
        "persona": {
            "nombres": "Ana",
            "apellidos": "Pérez",
            "tipo_documento": "PASAPORTE",
            "numero_documento": "X123456",
            "email": "ana@example.org",
            "telefono": "+5350000000",
        },
    }


def valid_company_payload():
    return {
        "tipo_cliente": "EMPRESA",
        "empresa": {
            "razon_social": "Ejemplo Hotel Services S.A.",
            "identificador_fiscal": "FISCAL-001",
            "email": "contact@example.org",
        },
    }


def test_accepts_person_client_payload():
    payload = ClientCreate.model_validate(valid_person_payload())

    assert payload.tipo_cliente == "PERSONA"
    assert payload.persona.numero_documento == "X123456"
    assert payload.empresa is None


def test_accepts_company_client_payload():
    payload = ClientCreate.model_validate(valid_company_payload())

    assert payload.tipo_cliente == "EMPRESA"
    assert payload.empresa.identificador_fiscal == "FISCAL-001"
    assert payload.persona is None


@pytest.mark.parametrize(
    "payload",
    [
        {"tipo_cliente": "PERSONA"},
        {
            "tipo_cliente": "PERSONA",
            "persona": valid_person_payload()["persona"],
            "empresa": valid_company_payload()["empresa"],
        },
        {
            "tipo_cliente": "EMPRESA",
            "persona": valid_person_payload()["persona"],
        },
        {
            "tipo_cliente": "OTRO",
            "persona": valid_person_payload()["persona"],
        },
    ],
)
def test_rejects_invalid_client_discriminator_or_payload(payload):
    with pytest.raises(ValidationError):
        ClientCreate.model_validate(payload)


def test_rejects_invalid_document_type():
    payload = valid_person_payload()
    payload["persona"]["tipo_documento"] = "LICENCIA"

    with pytest.raises(ValidationError):
        ClientCreate.model_validate(payload)


@pytest.mark.parametrize("email", ["no-es-email", "ana@", "@example.org", "ana example.org"])
def test_rejects_invalid_email(email):
    payload = valid_person_payload()
    payload["persona"]["email"] = email

    with pytest.raises(ValidationError):
        ClientCreate.model_validate(payload)


def test_rejects_non_positive_foreign_key_ids():
    payload = valid_person_payload()
    payload["persona"]["id_pais_nacionalidad"] = 0

    with pytest.raises(ValidationError):
        ClientCreate.model_validate(payload)
