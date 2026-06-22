"""Configuration using environment variables."""
import os
from typing import Optional

class Settings:
    app_name: str = os.getenv('APP_NAME', 'Política Transparente Brasil')
    debug: bool = os.getenv('DEBUG', 'false').lower() == 'true'
    database_url: str = os.getenv('DATABASE_URL', 'postgresql+asyncpg://bra_user:bra_password@localhost:5432/bra_db')
    redis_url: str = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
    neo4j_url: str = os.getenv('NEO4J_URL', 'bolt://localhost:7687')
    neo4j_user: str = os.getenv('NEO4J_USER', 'neo4j')
    neo4j_password: str = os.getenv('NEO4J_PASSWORD', 'testpassword')
    secret_key: str = os.getenv('SECRET_KEY', 'changeme')

settings = Settings()
