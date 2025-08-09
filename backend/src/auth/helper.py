import re , jwt , secrets , string
from jwt.exceptions import (
    InvalidSignatureError , 
    DecodeError , 
    ExpiredSignatureError ,
    )
from datetime import datetime , timedelta
from src.databases.Postgres import AsyncSession
from src.managers import user_manager
from src.databases.Redis import redis_manager
from .schemas import SignupUser , LoginUser 
from fastapi.responses import JSONResponse 
from fastapi import status
from src.config import jwt_settings
from .mail import send_emails_async
from src.config import auth_token_settings , auth_settings



async def parse_and_add_time(time_str):
    if not re.fullmatch(r'(\d+[dhms](\s)?)+', time_str.strip()):
        raise ValueError("Invalid time format. Expected format: '1d 2h 3m 4s'")
    time_units = {'d': 'days', 'h': 'hours', 'm': 'minutes', 's': 'seconds'}
    matches = re.findall(r'(\d+)([dhms])', time_str)
    delta_kwargs = {time_units[unit]: int(value) for value, unit in matches}
    new_timestamp = datetime.now() + timedelta(**delta_kwargs)
    return int(new_timestamp.timestamp())

async def encode_jwt(payload , expiry):
    if expiry:
        if not isinstance(expiry ,str): 
            return {'token':"expiry must be a string with format: '1d 2h 3m 4s'", 'code':400}
        try :
            expiry = await parse_and_add_time(expiry)
            payload['exp'] = expiry
        except ValueError as e:
            return {'token':f'ValueError: {e}', 'code':400}
    token = jwt.encode(payload, jwt_settings.secret, algorithm=jwt_settings.algorithm)
    return {'token':token, 'code':200}

async def verify_jwt(jwt_token: str):
        try :
            payload = jwt.decode(jwt=jwt_token, key=jwt_settings.secret, algorithms=jwt_settings.algorithm)
            return {'payload':payload , 'code':200}
        except (InvalidSignatureError , DecodeError , ExpiredSignatureError) as e:
            return {'msg':e.args[0] , 'code':401}
        except Exception as e:
            return {'msg':f"Unexpected error: {e}" , 'code':500}

async def get_refresh_token( user_id: str,  session: AsyncSession,expiry: str = '7d'):
    user = await user_manager.get_user_by_id(user_id=user_id , session=session)
    payload = {
        'user_id' : str(user.user_id),
    }
    refresh_token = await encode_jwt(payload=payload , expiry=expiry)
    return refresh_token        

async def get_access_token(refresh_token: str , session: AsyncSession):
    data = await verify_jwt(refresh_token)
    if data.get('code')!=200:
        return data
    refresh_payload = data.get('payload')
    user = await user_manager.get_user_by_id(user_id=refresh_payload.get('user_id'), session=session)
    access_payload = {
        'user_id' : str(user.user_id),
        'username' : user.username,
    }
    access_token = await encode_jwt(payload=access_payload , expiry=auth_settings.access_token_exp_time)
    return access_token

async def login_user(verify_user: LoginUser , session: AsyncSession):
    user = await user_manager.get_user_by_username(username=verify_user.username , session=session)
    if not user or verify_user.password != user.password:
        return JSONResponse(content='Username or Password Invalid' , status_code=status.HTTP_401_UNAUTHORIZED)
    refresh_token = await get_refresh_token(user_id=user.user_id , session=session)
    if refresh_token.get('code')!=200:
        return JSONResponse(content=refresh_token.get('msg') , status_code=refresh_token.get('code'))
    access_token = await get_access_token(refresh_token=refresh_token.get('token') , session=session)
    response = JSONResponse(content={'access_token':access_token.get('token')} , status_code=status.HTTP_200_OK)
    response.set_cookie(
                key=auth_token_settings.refresh_token , 
                value=refresh_token.get('token'),
                httponly=True,
                samesite='lax',
                secure=False,
                )
    return response

async def register_new_user(user: SignupUser , session: AsyncSession):
    verify_user1 = await user_manager.verify_if_username_exists(username=user.username , session=session)
    if verify_user1:    
        return JSONResponse(content={'field':'username', 'message':'Username Already Registered'} , status_code=status.HTTP_409_CONFLICT)
    verify_user2 = await user_manager.verify_if_email_exists(email=user.email , session=session)
    if verify_user2:    
        return JSONResponse(content={'field':'email', 'message':'Email Already Registered'} , status_code=status.HTTP_409_CONFLICT)
    userdetails = user.model_dump()
    ver_token = secrets.token_urlsafe(16)
    await redis_manager.setex_variable(name=f'register:{ver_token}' , time=auth_settings.details_exp_time , value=userdetails)
    otp = ''.join(secrets.choice(string.digits) for _ in range(6))
    await redis_manager.setex_variable(name=f'otp:{ver_token}' , time=auth_settings.otp_exp_time , value=otp)
    await send_emails_async(name=user.full_name, username=user.username , email=user.email , otp=otp , time=auth_settings.otp_exp_time)
    response = JSONResponse(content='Verify OTP Sent to Registered Email' , status_code=status.HTTP_200_OK)
    response.set_cookie(
                key=auth_token_settings.verification_token , 
                value=ver_token,
                httponly=True,
                samesite='lax',
                secure=False
                )
    return response

async def resend_otp( ver_token:str ):
    userdata = await redis_manager.get_variable(f'register:{ver_token}')
    if not userdata:
        return JSONResponse(content='Cannont Resend OTP' , status_code=status.HTTP_409_CONFLICT)
    otp = ''.join(secrets.choice(string.digits) for _ in range(6))
    await redis_manager.setex_variable(name=f'otp:{ver_token}' , time=auth_settings.otp_exp_time , value=otp)
    await send_emails_async(name=userdata.get('full_name'), username=userdata.get('username') , email=userdata.get('email') , otp=otp , time=auth_settings.otp_exp_time)
    return JSONResponse(content='OTP Sent' , status_code=status.HTTP_200_OK)

async def verify_otp(otp:str , ver_token:str , session: AsyncSession):
    saved_otp = await redis_manager.get_variable(f'otp:{ver_token}')
    userdata = await redis_manager.get_variable(f'register:{ver_token}')
    if not saved_otp or not userdata or saved_otp != otp:
        return JSONResponse(content='Invalid OTP' , status_code=status.HTTP_400_BAD_REQUEST)
    if saved_otp == otp:
        user = await user_manager.create_user(user=SignupUser(**userdata) , session=session)
        await redis_manager.delete_variable([f'register:{ver_token}',f'otp:{ver_token}'])
        refresh_token = await get_refresh_token(user_id=user.user_id , session=session)
        if refresh_token.get('code')!=200:
            return JSONResponse(content=refresh_token.get('msg') , status_code=refresh_token.get('code'))
        access_token = await get_access_token(refresh_token=refresh_token.get('token') , session=session)
        response = JSONResponse(content={'access_token':access_token.get('token')} , status_code=status.HTTP_200_OK)
        response.set_cookie(
                    key=auth_token_settings.refresh_token ,
                    value=refresh_token.get('token'),
                    httponly=True,
                    samesite='lax',
                    secure=False
                    )
        response.delete_cookie(key=auth_token_settings.verification_token)
        return response

async def delete_account( payload: dict , session: AsyncSession):
    user = await user_manager.get_user_by_id(user_id=payload.get('user_id') , session=session)
    if not user:
        return JSONResponse(content='User Not Found' , status_code=status.HTTP_404_NOT_FOUND)
    await user_manager.delete_user(user_id=payload.get('user_id') , session=session)
    response =  JSONResponse(content='Account deleted' , status_code=status.HTTP_200_OK)
    response.delete_cookie(key=auth_token_settings.refresh_token)
    return response

# async def is_logged_in(refresh_token: str , session: AsyncSession):
#     data = await verify_jwt(refresh_token)
#     if data.get('code')!=200:
#         return JSONResponse(content=False , status_code=status.HTTP_401_UNAUTHORIZED)
#     payload = data.get('payload')
#     user = await user_manager.get_user_by_id(user_id=payload.get('user_id') , session=session)
#     if not user:
#         return JSONResponse(content=False , status_code=status.HTTP_401_UNAUTHORIZED)
#     return JSONResponse(content=True , status_code=status.HTTP_200_OK)