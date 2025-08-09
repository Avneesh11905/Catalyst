from fastapi import APIRouter , Depends , status , File , Cookie 
from fastapi.responses import JSONResponse
from src.databases.Postgres import get_postgres_session , AsyncSession
from src.managers.dataset import dataset_manager , DatasetCreateModel
from auth.helper import verify_jwt 
datasets_router = APIRouter()

@datasets_router.post("/create-dataset")
async def create_dataset(dataset: DatasetCreateModel , file: File = File(...), X_REFRESH_TOKEN: str|None=Cookie(None) , session: AsyncSession = Depends(get_postgres_session)):
    if not X_REFRESH_TOKEN:
        return JSONResponse(content='Unauthorized' , status_code=status.HTTP_401_UNAUTHORIZED)
    payload = await verify_jwt(X_REFRESH_TOKEN)
    response = await dataset_manager.create_dataset_table(dataset.model_dump() , session)
    
    pass