# -*- coding: utf-8 -*-
import json

from config.base import settings
from loguru import logger
from datetime import datetime
from service import Services
from service import BaseMongoRepository
from dto.workspace import (
    WorkspaceIntegrationDTO
)
from util.helper import  get_md5
from pymongo import UpdateOne



class Workspace(BaseMongoRepository):
    def __init__(self):
        super().__init__()

        self.mongo = Services.mongo()
        self.collection_user = self.get_collection(settings.MONGO_COLLECTION_USER)
        self.collection_integration = self.get_collection(
            settings.MONGO_COLLECTION_WORKSPACE_INTEGRATION
        )
        self.collection_user_integration = self.get_collection(
            settings.MONGO_COLLECTION_USER_INTEGRATION
        )

    def add_integration(self, dto: WorkspaceIntegrationDTO):
        data = []
        operations = []

        listUserId = set()

        if dto.listUserId:
            if len(dto.listUserId) > 0:
                listUserId.update(dto.listUserId)

        if dto.listUserEmail:
            if len(dto.listUserEmail) > 0:
                usersByEmail = self.collection_user.find(
                    {"email": {"$in": dto.listUserEmail}}
                )
                usersByEmail = list(usersByEmail)
                if len(usersByEmail) < 1:
                    raise Exception("There is no match in the email list")
                listUserId.update([item["_id"] for item in usersByEmail])

        dto.listUserId = list(listUserId)

        for user_id in dto.listUserId:
            _id = get_md5(f"{user_id}_{dto.workspaceId}")
            doc = {
                "userId": user_id,
                "workspaceId": dto.workspaceId,
                "permission": dto.permission,
                "invitedBy": dto.invitedBy,
                "invitedAt": datetime.now(),
            }
            operations.append(UpdateOne({"_id": _id}, {"$set": doc}, upsert=True))
            data.append(doc)

            if len(operations) == 10:
                self.bulk_integration_operation(operations)
                operations = []

        if len(operations) > 0:
            self.bulk_integration_operation(operations)

        return data


    def bulk_integration_operation(self, operations: list):
        try:
            result = self.collection_integration.bulk_write(operations)
            logger.info(f"success integrating {result.upserted_count} documents")
        except Exception as e:
            logger.error(
                f"failed integrating {len(operations)} documents. \nerror: {e} \noperations: \n{operations}"
            )

