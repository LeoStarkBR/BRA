import asyncio
from database.connection import AsyncSessionLocal
from etl.camara.service import CamaraETLService

async def main():
    print("Iniciando sincronização de deputados federais (Câmara)...")
    service = CamaraETLService()
    async with AsyncSessionLocal() as session:
        count = await service.sync_deputados(session)
        print(f"ETL Concluído! {count} deputados importados no banco de dados.")

if __name__ == "__main__":
    asyncio.run(main())
