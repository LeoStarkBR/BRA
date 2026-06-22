"""Company and expense normalization utilities."""
import re
from typing import Optional

def normalize_company_name(name: str) -> str:
    """Normalize company name by removing extra spaces and special chars."""
    if not name:
        return ""
    name = name.upper()
    name = re.sub(r'[^A-Z0-9\s]', '', name)
    name = re.sub(r'\s+', ' ', name).strip()
    return name

def categorize_expense(description: str, cnae: Optional[str] = None) -> str:
    """Categorize expense based on description and CNAE."""
    desc = (description or "").upper()
    
    categories = {
        'COMBUSTIVEL': ['COMBUSTIVEL', 'GASOLINA', 'DIESEL', 'POSTO', 'LUBRIFICANTE'],
        'HOTEL': ['HOTEL', 'HOSPEDAGEM', 'POUSADA'],
        'PASSAGENS': ['PASSAGEM', 'AEREA', 'AÉREA', 'VOO', 'AEROLINEAS', 'GOL', 'LATAM', 'AZUL'],
        'ALIMENTACAO': ['ALIMENTACAO', 'RESTAURANTE', 'LANCHONETE', 'REFEICAO', 'SUPERMERCADO'],
        'ALUGUEL': ['ALUGUEL', 'LOCACAO', 'IMOBILIARIA', 'CONDOMINIO'],
        'PUBLICIDADE': ['PUBLICIDADE', 'PROPAGANDA', 'MARKETING', 'GRAFICA', 'IMPRESSAO', 'DIVULGACAO'],
        'CONSULTORIA': ['CONSULTORIA', 'ASSESSORIA', 'PESQUISA', 'ADVOCACIA', 'JURIDICO'],
        'TECNOLOGIA': ['SOFTWARE', 'INFORMATICA', 'TECNOLOGIA', 'HOSPEDAGEM DE SITE', 'INTERNET'],
        'TRANSPORTE': ['TAXI', 'UBER', 'LOCACAO DE VEICULO', 'PEDAGIO', 'ESTACIONAMENTO'],
        'SERVICOS': ['LIMPEZA', 'SEGURANCA', 'MANUTENCAO', 'CORREIOS', 'TELEFONIA'],
    }
    
    for category, keywords in categories.items():
        if any(keyword in desc for keyword in keywords):
            return category
            
    return 'OUTROS'
