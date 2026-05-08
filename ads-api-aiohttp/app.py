from aiohttp import web
import logging
from config import Config
from db import init_db, close_db
from routes import setup_routes

async def init_app() -> web.Application:
    """Инициализация приложения"""
    app = web.Application()

    app['config'] = Config

    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)

    await init_db()
    logger.info("Database initialized")

    setup_routes(app)

    async def on_shutdown(app: web.Application) -> None:
        await close_db()
        logger.info("Database connection closed")

    app.on_shutdown.append(on_shutdown)

    return app

async def main() -> None:
    """Основная функция запуска"""
    app = await init_app()

    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, host='0.0.0.0', port=8080)
    await site.start()

    print("=" * 50)
    print("🚀 Сервер aiohttp запущен!")
    print("📝 API для объявлений")
    print("📍 http://localhost:8080")
    print("\n📌 Доступные эндпоинты:")
    print("  POST   /advertisements              - Создать объявление")
    print("  GET    /advertisements/{id}         - Получить объявление")
    print("  PUT    /advertisements/{id}         - Полностью обновить")
    print("  PATCH  /advertisements/{id}         - Частично обновить")
    print("  DELETE /advertisements/{id}         - Удалить объявление")
    print("  GET    /advertisements              - Список объявлений (с пагинацией)")
    print("=" * 50)

    await asyncio.Event().wait()

if __name__ == '__main__':
    import asyncio
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Сервер остановлен")
