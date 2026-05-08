from aiohttp import web
from sqlalchemy import select, update, delete
from models import Advertisement
from db import AsyncSessionLocal
import json

def validate_non_empty_string(value: str, field_name: str) -> tuple[bool, str]:
    """Валидация строковых полей"""
    if not isinstance(value, str):
        return False, f'Field {field_name} must be a string'
    if not value.strip():
        return False, f'Field {field_name} must be non-empty'
    return True, ""

def validate_required_fields(data: dict, fields: list) -> tuple[bool, str]:
    """Проверка обязательных полей"""
    for field in fields:
        if field not in data:
            return False, f'Missing field: {field}'
        valid, error = validate_non_empty_string(data[field], field)
        if not valid:
            return False, error
    return True, ""

class AdvertisementHandlers:

    @staticmethod
    async def create_ad(request: web.Request) -> web.Response:
        """Создание нового объявления"""
        try:
            if request.content_type != 'application/json':
                return web.json_response(
                    {'error': 'Content-Type must be application/json'},
                    status=400
                )

            try:
                data = await request.json()
            except json.JSONDecodeError:
                return web.json_response(
                    {'error': 'Invalid JSON body'},
                    status=400
                )

            valid, error = validate_required_fields(
                data, ['title', 'description', 'owner']
            )
            if not valid:
                return web.json_response({'error': error}, status=400)

            async with AsyncSessionLocal() as session:
                ad = Advertisement(
                    title=data['title'].strip(),
                    description=data['description'].strip(),
                    owner=data['owner'].strip()
                )
                session.add(ad)
                await session.commit()
                await session.refresh(ad)

                return web.json_response(ad.to_dict(), status=201)

        except Exception as e:
            return web.json_response(
                {'error': f'Database error: {str(e)}'},
                status=500
            )

    @staticmethod
    async def get_ad(request: web.Request) -> web.Response:
        """Получение объявления по ID"""
        ad_id = request.match_info.get('ad_id')

        try:
            async with AsyncSessionLocal() as session:
                result = await session.execute(
                    select(Advertisement).where(Advertisement.id == ad_id)
                )
                ad = result.scalar_one_or_none()

                if not ad:
                    return web.json_response(
                        {'error': 'Advertisement not found'},
                        status=404
                    )

                return web.json_response(ad.to_dict(), status=200)

        except Exception as e:
            return web.json_response(
                {'error': f'Database error: {str(e)}'},
                status=500
            )

    @staticmethod
    async def update_ad_full(request: web.Request) -> web.Response:
        """Полное обновление объявления (PUT)"""
        ad_id = request.match_info.get('ad_id')

        try:
            if request.content_type != 'application/json':
                return web.json_response(
                    {'error': 'Content-Type must be application/json'},
                    status=400
                )

            try:
                data = await request.json()
            except json.JSONDecodeError:
                return web.json_response(
                    {'error': 'Invalid JSON body'},
                    status=400
                )

            valid, error = validate_required_fields(
                data, ['title', 'description', 'owner']
            )
            if not valid:
                return web.json_response({'error': error}, status=400)

            async with AsyncSessionLocal() as session:
                result = await session.execute(
                    select(Advertisement).where(Advertisement.id == ad_id)
                )
                ad = result.scalar_one_or_none()

                if not ad:
                    return web.json_response(
                        {'error': 'Advertisement not found'},
                        status=404
                    )

                ad.title = data['title'].strip()
                ad.description = data['description'].strip()
                ad.owner = data['owner'].strip()

                await session.commit()
                await session.refresh(ad)

                return web.json_response(ad.to_dict(), status=200)

        except Exception as e:
            return web.json_response(
                {'error': f'Database error: {str(e)}'},
                status=500
            )

    @staticmethod
    async def update_ad_partial(request: web.Request) -> web.Response:
        """Частичное обновление объявления (PATCH)"""
        ad_id = request.match_info.get('ad_id')

        try:
            if request.content_type != 'application/json':
                return web.json_response(
                    {'error': 'Content-Type must be application/json'},
                    status=400
                )

            try:
                data = await request.json()
            except json.JSONDecodeError:
                return web.json_response(
                    {'error': 'Invalid JSON body'},
                    status=400
                )

            async with AsyncSessionLocal() as session:
                result = await session.execute(
                    select(Advertisement).where(Advertisement.id == ad_id)
                )
                ad = result.scalar_one_or_none()

                if not ad:
                    return web.json_response(
                        {'error': 'Advertisement not found'},
                        status=404
                    )

                if 'title' in data:
                    valid, error = validate_non_empty_string(data['title'], 'title')
                    if not valid:
                        return web.json_response({'error': error}, status=400)
                    ad.title = data['title'].strip()

                if 'description' in data:
                    valid, error = validate_non_empty_string(data['description'], 'description')
                    if not valid:
                        return web.json_response({'error': error}, status=400)
                    ad.description = data['description'].strip()

                if 'owner' in data:
                    valid, error = validate_non_empty_string(data['owner'], 'owner')
                    if not valid:
                        return web.json_response({'error': error}, status=400)
                    ad.owner = data['owner'].strip()

                await session.commit()
                await session.refresh(ad)

                return web.json_response(ad.to_dict(), status=200)

        except Exception as e:
            return web.json_response(
                {'error': f'Database error: {str(e)}'},
                status=500
            )

    @staticmethod
    async def delete_ad(request: web.Request) -> web.Response:
        """Удаление объявления"""
        ad_id = request.match_info.get('ad_id')

        try:
            async with AsyncSessionLocal() as session:
                result = await session.execute(
                    select(Advertisement).where(Advertisement.id == ad_id)
                )
                ad = result.scalar_one_or_none()

                if not ad:
                    return web.json_response(
                        {'error': 'Advertisement not found'},
                        status=404
                    )

                await session.delete(ad)
                await session.commit()

                return web.Response(status=204)

        except Exception as e:
            return web.json_response(
                {'error': f'Database error: {str(e)}'},
                status=500
            )

def setup_routes(app: web.Application) -> None:
    """Настройка маршрутов"""
    app.router.add_post('/advertisements', AdvertisementHandlers.create_ad)
    app.router.add_get('/advertisements/{ad_id}', AdvertisementHandlers.get_ad)
    app.router.add_put('/advertisements/{ad_id}', AdvertisementHandlers.update_ad_full)
    app.router.add_patch('/advertisements/{ad_id}', AdvertisementHandlers.update_ad_partial)
    app.router.add_delete('/advertisements/{ad_id}', AdvertisementHandlers.delete_ad)

    app.router.add_get('/advertisements', AdvertisementHandlers.list_ads)

    AdvertisementHandlers.list_ads = staticmethod(AdvertisementHandlers._list_ads)

    @staticmethod
    async def _list_ads(request: web.Request) -> web.Response:
        """Получение списка объявлений с пагинацией"""
        try:
            page = int(request.query.get('page', 1))
            per_page = min(int(request.query.get('per_page', 10)), 100)
            offset = (page - 1) * per_page

            async with AsyncSessionLocal() as session:
                from sqlalchemy import func
                total_result = await session.execute(
                    select(func.count()).select_from(Advertisement)
                )
                total = total_result.scalar()

                result = await session.execute(
                    select(Advertisement)
                    .order_by(Advertisement.created_at.desc())
                    .limit(per_page)
                    .offset(offset)
                )
                ads = result.scalars().all()

                return web.json_response({
                    'items': [ad.to_dict() for ad in ads],
                    'total': total,
                    'page': page,
                    'per_page': per_page,
                    'pages': (total + per_page - 1) // per_page if total > 0 else 0
                }, status=200)

        except Exception as e:
            return web.json_response(
                {'error': f'Database error: {str(e)}'},
                status=500
            )

    AdvertisementHandlers._list_ads = _list_ads
    AdvertisementHandlers.list_ads = staticmethod(_list_ads)
