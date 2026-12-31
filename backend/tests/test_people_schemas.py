import pytest
from pydantic import ValidationError

from app.modules.people.schemas import PersonCreate, PersonUpdate


def test_person_schema_strict_validation_and_nullable_fields():
    person=PersonCreate.model_validate({
        "nombres":" Ana ","apellidos":" Pérez ","tipo_documento":"PASAPORTE",
        "numero_documento":"X123","email":"ana@example.org",
    })
    assert person.nombres=="Ana"
    with pytest.raises(ValidationError):
        PersonCreate.model_validate({"nombres":"Ana","apellidos":"Pérez","tipo_documento":"OTRO","numero_documento":"1","unexpected":True})
    with pytest.raises(ValidationError):
        PersonCreate.model_validate({"nombres":"Ana","apellidos":"Pérez","tipo_documento":"OTRO","numero_documento":"1","email":"bad"})
    with pytest.raises(ValidationError):
        PersonUpdate.model_validate({})
    with pytest.raises(ValidationError):
        PersonUpdate.model_validate({"nombres":None})
    assert PersonUpdate.model_validate({"email":None}).email is None
