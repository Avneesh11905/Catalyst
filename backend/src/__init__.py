from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from src.config import frontend_settings
from src.databases.Redis import reset_redis
from src.databases.Postgres import init_postgres_db 
from .auth.route import auth_router
from .auth.middleware import AuthMiddleware

@asynccontextmanager
async def lifespan(app : FastAPI):
    try:
        print('Starting up....')
        await init_postgres_db()
        await reset_redis()
        print('Started')
    except Exception as e:
        print(e)
    yield 
    try:
        print('Shutting Down....')
        print('Done')
    except Exception as e:
        print(e)

app = FastAPI(title='Catalyst', version='0.0.1' , lifespan=lifespan )

front_ports = [3000]
hosts = ['localhost' , '0.0.0.0' ]
origins = [f'http://{host}:{front_port}' for host in hosts for front_port in front_ports]
origins.append(frontend_settings.url) if frontend_settings.url else None

app.add_middleware(AuthMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router,prefix="/auth" , tags=["Auth"])





from fastapi import Depends
from src.auth.middleware import check_authorisation
from fastapi import status
# import pandas as pd
# from src.databases.Postgres import get_postgres_session , AsyncSession
# from src.managers.dataset import dataset_manager , DatasetCreateModel
# from uuid import UUID
# @app.get('/api/datasets')
# async def get_datasets( session: AsyncSession = Depends(get_postgres_session)):
#     dataset_model = DatasetCreateModel(
#             dataset_name="banking_data",
#             user_id=UUID("1d9aa35d-c146-48eb-ba8c-0d28b83f8df0"),
#             status="initial",
#         )
#     await dataset_manager.create_dataset_table(pd.read_csv("D:/Avneesh/Code/Catalyst/v1/Datasets/banking_data.csv"), dataset_model , session)
#     # await dataset_manager.delete_dataset_by_dataset_id(UUID("d933b60c-7841-48d6-9a01-c3bf2cb67e4d"), session)
#     return {'done': True}


@app.get('/test')
async def timepass(payload: JSONResponse | dict = Depends(check_authorisation)):
    if isinstance(payload, dict):
        return JSONResponse(content=payload,status_code=status.HTTP_200_OK)
    elif isinstance(payload, JSONResponse):
        return  payload
