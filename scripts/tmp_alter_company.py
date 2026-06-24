import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text
from backend.core.config import settings

async def alter_companies():
    engine = create_async_engine(settings.database_url, echo=True)
    async with engine.begin() as conn:
        try:
            await conn.execute(text("ALTER TABLE companies ADD COLUMN nome_fantasia VARCHAR(512);"))
        except Exception as e:
            print(f"Skipping nome_fantasia: {e}")
        try:
            await conn.execute(text("ALTER TABLE companies ADD COLUMN cnae VARCHAR(256);"))
        except Exception: pass
        try:
            await conn.execute(text("ALTER TABLE companies ADD COLUMN data_abertura DATE;"))
        except Exception: pass
        try:
            await conn.execute(text("ALTER TABLE companies ADD COLUMN capital_social FLOAT DEFAULT 0.0;"))
        except Exception: pass
        try:
            await conn.execute(text("ALTER TABLE companies ADD COLUMN qsa TEXT;"))
        except Exception: pass
        try:
            await conn.execute(text("ALTER TABLE companies ADD COLUMN valor_total_recebido FLOAT DEFAULT 0.0;"))
        except Exception: pass
        try:
            await conn.execute(text("ALTER TABLE companies ADD COLUMN quantidade_transacoes INTEGER DEFAULT 0;"))
        except Exception: pass
        try:
            await conn.execute(text("ALTER TABLE companies ADD COLUMN quantidade_parlamentares INTEGER DEFAULT 0;"))
        except Exception: pass
        try:
            await conn.execute(text("ALTER TABLE companies ADD COLUMN qtd_deputados INTEGER DEFAULT 0;"))
        except Exception: pass
        try:
            await conn.execute(text("ALTER TABLE companies ADD COLUMN qtd_senadores INTEGER DEFAULT 0;"))
        except Exception: pass
        try:
            await conn.execute(text("ALTER TABLE companies ADD COLUMN anos_ativos VARCHAR(256);"))
        except Exception: pass
        try:
            await conn.execute(text("ALTER TABLE companies ADD COLUMN categorias_de_despesa TEXT;"))
        except Exception: pass

    await engine.dispose()
    print("Alter completed")

if __name__ == "__main__":
    asyncio.run(alter_companies())
