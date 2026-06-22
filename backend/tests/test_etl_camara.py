"""Basic tests for Camara ETL components (mapper and validators)."""
from etl.camara.mapper import map_deputado
from etl.camara.validators import DeputadoRaw, DeputadoMapped


def test_map_deputado_basic():
    raw = {"id": "123", "nome": "Fulano", "nomeCivil": "Fulano Silva", "siglaPartido": "ABC", "siglaUf": "SP"}
    mapped = map_deputado(raw)
    assert mapped['id'] == 123
    assert mapped['nome'] == 'Fulano'


def test_validators():
    raw = {"id": 321, "nome": "Beltrano", "nomeCivil": "Beltrano Souza", "siglaPartido": "XYZ", "siglaUf": "RJ"}
    d = DeputadoRaw.model_validate(raw)
    assert d.id == 321
    mapped = map_deputado(d.model_dump())
    dm = DeputadoMapped.model_validate(mapped)
    assert dm.nome == 'Beltrano'
