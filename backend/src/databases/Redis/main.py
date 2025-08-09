from redis.asyncio.client import PubSub
from src.config import redis_settings
import redis.asyncio as redis
import json

async def reset_redis():
    r = redis.Redis(
            host=redis_settings.host,
            port=redis_settings.port,
            db=redis_settings.db,
            password=redis_settings.password,
            )
    await r.flushall()
    await r.close()
    print("Redis reset successfully!")

class RedisManager():
    def __init__(self):
        self.r = redis.Redis(
            host=redis_settings.host,
            port=redis_settings.port,
            db=redis_settings.db,
            password=redis_settings.password,
            decode_responses=True)
        
    async def close(self):
        print('Closed Redis Manager')
        await self.r.close()

    async def setex_variable(self ,name: str , time:str ,value: str | int | list):
        await self.r.setex(name,time,json.dumps(value))

    async def set_variable(self ,VAR: str , value: str | int | list):
        await self.r.set(VAR, json.dumps(value))

    async def get_variable(self ,VAR: str) -> str | None:
        var = await self.r.get(VAR)
        return json.loads(var) if var else var

    async def delete_variable(self ,VAR: list):
        await self.r.delete(*VAR)


    # async def pubish_logs(self , channel: str , logs: RedisImageLogs | RedisComposeLogs):
    #     data = logs.model_dump_json()
    #     await self.r.publish(channel, data)


    # async def redis_pubsub_subscribe(self , channel: str ) -> PubSub:
    #     pubsub = self.r.pubsub()
    #     await pubsub.subscribe(channel)
    #     return pubsub
   
redis_manager = RedisManager()

class RedisSetManager():
    def __init__(self):
        self.r = redis.Redis(
            host=redis_settings.host,
            port=redis_settings.port,
            db=redis_settings.db,
            password=redis_settings.password,
            decode_responses=True
        )
    async def close(self):
        await self.r.close()
        print('Closed Redis Set Manager')  

    async def add_entity(self ,entity_name: str, entity: list):
        if entity == []:
            return 0
        var = await self.r.sadd(entity_name , *entity)
        return var

    async def remove_entity(self , entity_name: str, entity: list):
        var = await self.r.srem(entity_name , *entity)
        return var

    async def get_entity(self , entity_name: str) -> set:
        vars = await self.r.smembers(entity_name)
        return vars

redis_set_manager = RedisSetManager()


