"""Mapping helpers for Câmara ETL."""
from typing import Dict, Any


def map_deputado(raw: Dict[str, Any]) -> Dict[str, Any]:
    """Map raw deputado payload to our politician model dict.

    This is a lightweight mapper and should be extended with validation.
    """
    mapped = {
        "id": int(raw.get("id") or 0),
        "nome": raw.get("nome") or raw.get("nome"),
        "nome_civil": raw.get("nomeCivil"),
        "partido": raw.get("siglaPartido"),
        "estado": raw.get("siglaUf"),
        # other fields can be mapped as needed
    }
    return mapped
