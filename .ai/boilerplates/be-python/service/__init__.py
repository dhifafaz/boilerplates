

from loguru import logger
from config.base import settings as settings_conf
from util.mongo import MongoService, NewMongoService
from util.redis import (
    RedisService,
    AsyncRedisService,
    NewRedisService,
)


MAIN_DB_COLLECTIONS = [
    settings_conf.MONGO_COLLECTION_USER,
    settings_conf.MONGO_COLLECTION_USER_INTEGRATION,
    settings_conf.MONGO_COLLECTION_WORKSPACE_INTEGRATION,
    settings_conf.MONGO_COLLECTION_USER_WORKSPACE,
    settings_conf.MONGO_COLLECTION_GROUP,
    settings_conf.MONGO_COLLECTION_PERMISSION,
    settings_conf.MONGO_COLLECTION_WORKSPACE,
    f"v_{settings_conf.MONGO_COLLECTION_WORKSPACE}",
    f"v_{settings_conf.MONGO_COLLECTION_PERMISSION}",
    f"v_{settings_conf.MONGO_COLLECTION_GROUP}",
    f"v_{settings_conf.MONGO_COLLECTION_USER}",
]

def change_fields(
    datum: dict, replace_fields: dict = {}, add_fields: dict = {}
) -> dict:
    for new_field, old_field in replace_fields.items():
        if old_field in datum:
            datum[new_field] = datum.pop(old_field)

    for new_field, value in add_fields.items():
        if isinstance(value, str) and str(value).startswith("$$"):
            value = datum.get(str(value).removeprefix("$$"), None)
        datum[new_field] = value

    return datum


def change_field_id(data, replace_fields: dict = {}, add_fields: dict = {}):
    if isinstance(data, list):
        for datum in data:
            replace_fields["id"] = "_id"
            datum = change_fields(datum, replace_fields, add_fields)

    elif isinstance(data, dict):
        replace_fields["id"] = "_id"
        data = change_fields(data, replace_fields, add_fields)

    return data


class BaseMongoRepository:
    def __init__(self):
        self.mongo = Services.mongo()

        if settings_conf.USE_MAIN_MONGO_DB and settings_conf.MAIN_MONGO_URI:
            self.main_mongo = NewMongoService(
                uri=settings_conf.MAIN_MONGO_URI
            ).get_client()

    def get_connection(self, main: bool = False):
        if main:
            if settings_conf.USE_MAIN_MONGO_DB and settings_conf.MAIN_MONGO_URI:
                return self.main_mongo
            else:
                return self.mongo
        else:
            return self.mongo

    def get_collection(self, collection_name: str, db: str = ""):
        db_name = db or settings_conf.MONGO_DB
        use_main_client = False

        if settings_conf.USE_MAIN_MONGO_DB and db == "":
            if collection_name in MAIN_DB_COLLECTIONS:
                db_name = (
                    settings_conf.MAIN_MONGO_DB
                    if settings_conf.MAIN_MONGO_DB
                    else settings_conf.MONGO_DB
                )

                use_main_client = True

                # logger.info(f"Using main mongo db main : {db_name}")
            else:
                db_name = settings_conf.MONGO_DB

        client = self.mongo
        if use_main_client:
            client = self.main_mongo

        logger.info(
            f"{collection_name} Using {'main' if use_main_client  else 'default'}, with db : {db_name}"
        )

        return client[db_name][collection_name]

    def get_collection_by_db(self, db: str, collection_name: str):
        db_name = db
        client = self.mongo

        logger.info(f"{collection_name} Using 'default', with db : {db_name}")

        return client[db_name][collection_name]

    def get_database(self, collection_name: str):
        db_name = settings_conf.MONGO_DB
        use_main_client = False

        if settings_conf.USE_MAIN_MONGO_DB:
            if collection_name in MAIN_DB_COLLECTIONS:
                db_name = (
                    settings_conf.MAIN_MONGO_DB
                    if settings_conf.MAIN_MONGO_DB
                    else settings_conf.MONGO_DB
                )

                use_main_client = True

                logger.info(
                    f"Collection {collection_name} Using main mongo db main : {db_name}"
                )
            else:
                db_name = settings_conf.MONGO_DB

        client = self.mongo
        if use_main_client:
            client = self.main_mongo

        return client[db_name]

    def get_database_name(self, collection_name: str):
        db_name = settings_conf.MONGO_DB

        if settings_conf.USE_MAIN_MONGO_DB:
            if collection_name in MAIN_DB_COLLECTIONS:
                db_name = (
                    settings_conf.MAIN_MONGO_DB
                    if settings_conf.MAIN_MONGO_DB
                    else settings_conf.MONGO_DB
                )
                logger.info(
                    f"Collection {collection_name} Using main mongo db main : {db_name}"
                )
            else:
                db_name = settings_conf.MONGO_DB

        return db_name


class Services:

    
    @staticmethod
    def mongo():
        return MongoService()

    @staticmethod
    def redis():
        return RedisService()

    @staticmethod
    def new_redis(db: int = None):
        return NewRedisService(db=db)

    @staticmethod
    def a_redis():
        return AsyncRedisService()

