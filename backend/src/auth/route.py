from fastapi import APIRouter ,  Depends ,  Cookie , status , Request
from fastapi.responses import JSONResponse 
from .schemas import SignupUser , LoginUser , VerifyOTP
from src.databases.Postgres import get_postgres_session ,  AsyncSession
from src.config import auth_token_settings
from src.databases.Redis import redis_manager
from src.auth.middleware import check_authorisation


from .helper import (
    register_new_user , 
    login_user , 
    get_access_token , 
    resend_otp , 
    verify_otp , 
    delete_account , 
    # is_logged_in
    )

auth_router = APIRouter()

@auth_router.post("/register")
async def register( user: SignupUser , X_VER_TOKEN: str|None=Cookie(None), X_REFRESH_TOKEN: str|None=Cookie(None) , session: AsyncSession = Depends(get_postgres_session)):
    if X_REFRESH_TOKEN:
        return JSONResponse(content='Already logged in' , status_code=status.HTTP_409_CONFLICT)
    if X_VER_TOKEN:
        await redis_manager.delete_variable([f'register:{X_VER_TOKEN}', f'verify:{X_VER_TOKEN}'])
    response = await register_new_user(user=user , session=session)
    return response

@auth_router.post("/verify-otp")
async def verify__otp( otp:VerifyOTP, X_VER_TOKEN: str|None=Cookie(None) , session: AsyncSession = Depends(get_postgres_session)):
    if not X_VER_TOKEN:
        return JSONResponse(content='Unauthorized' , status_code=status.HTTP_401_UNAUTHORIZED)
    response = await verify_otp(otp=otp.otp , ver_token=X_VER_TOKEN , session=session)
    return response

@auth_router.get('/resend-otp')
async def resend__otp( X_VER_TOKEN: str|None=Cookie(None) ):
   response = await resend_otp( ver_token=X_VER_TOKEN)
   return response

@auth_router.post("/login")
async def login( user: LoginUser , X_REFRESH_TOKEN: str|None=Cookie(None) , session: AsyncSession = Depends(get_postgres_session)):
    if X_REFRESH_TOKEN:
        return JSONResponse(content='Already logged in' , status_code=status.HTTP_409_CONFLICT)
    response = await login_user(user, session)
    return response

@auth_router.get("/refresh")
async def refresh( X_REFRESH_TOKEN: str|None=Cookie(None) , session: AsyncSession = Depends(get_postgres_session)):
    token = await get_access_token(refresh_token=X_REFRESH_TOKEN , session=session)
    if token.get('code')!=200:
        response = JSONResponse(content=token.get('msg') , status_code=token.get('code'))
        response.delete_cookie(key=auth_token_settings.refresh_token)
        return response
    response = JSONResponse(content=token.get('token'), status_code=status.HTTP_200_OK)
    return response

@auth_router.get("/logout")
async def logout():
    response = JSONResponse(content='Logged out' , status_code=status.HTTP_200_OK)
    response.delete_cookie(key=auth_token_settings.refresh_token)
    return response

@auth_router.delete('/delete-account')
async def delete__account(payload: JSONResponse | dict = Depends(check_authorisation), X_REFRESH_TOKEN: str|None=Cookie(None)  , session: AsyncSession = Depends(get_postgres_session)):
    if not X_REFRESH_TOKEN:
        return JSONResponse(content='Unauthorized' , status_code=status.HTTP_401_UNAUTHORIZED)
    if isinstance(payload, JSONResponse):
        return  payload
    if isinstance(payload, dict):
        response = await delete_account(payload=payload , session=session)
        return response
    else:
        return JSONResponse(content='Unauthorized' , status_code=status.HTTP_401_UNAUTHORIZED)
    
    
##############################################################################################################################
@auth_router.get("/logoutall")
async def logoutall():
    pass

# @auth_router.get("/isloggedin")
# async def isloggedin(request: Request ,X_REFRESH_TOKEN: str|None=Cookie(None) , session: AsyncSession = Depends(get_postgres_session)):
#     if not X_REFRESH_TOKEN:
#         return JSONResponse(content='Login or Register' , status_code=status.HTTP_401_UNAUTHORIZED)
#     response = await is_logged_in(refresh_token=X_REFRESH_TOKEN , session=session)
#     return response
