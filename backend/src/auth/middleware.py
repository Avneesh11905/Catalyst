from starlette.types import ASGIApp, Scope, Receive, Send
from starlette.requests import Request 
from fastapi import status
from starlette.responses import JSONResponse
from starlette.websockets import WebSocket
from src.auth.helper import verify_jwt
from src.databases.Redis import redis_manager

class AuthMiddleware:
    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send):
        scope_type = scope.get("type","")
        if scope_type not in {'http' ,'lifespan'}:
            response = JSONResponse(content='Not Allowed', status_code=status.HTTP_405_METHOD_NOT_ALLOWED)
            return await response(scope, receive, send)
        
        # AUTH = await redis_manager.get_variable('AUTH')
        # if not AUTH :
        #     return await self.app(scope, receive, send)

        path = scope.get("path","")
        method = scope.get("method","")
        print({'scope_type':scope_type , 'path':path , 'method':method} , scope.get("user"))

        if scope_type == "http" : 
            pass
            
        return await self.app(scope, receive, send)

async def check_authorisation(request: Request) -> JSONResponse | dict:
    access_token = request.headers.get('Authorization').removeprefix('Bearer ')
    payload = await verify_jwt(access_token)
    if payload.get('code')!=200:
        return JSONResponse(content=payload.get('msg') , status_code=status.HTTP_403_FORBIDDEN)
    return payload.get('payload')
