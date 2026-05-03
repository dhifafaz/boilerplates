# -*- coding: utf-8 -*-
import json
import bcrypt
import jmespath
import os
import pandas as pd
from pymongo import UpdateOne
from service import BaseMongoRepository

import concurrent.futures
import pydash as py_
import math
import time

from config.base import settings
from util.helper import encrypt, censor_email
from loguru import logger
from io import BytesIO
from datetime import datetime, timedelta
from service import Services
from service.workspace import Workspace
from dto.user import (
    UserDTO,
    UpdateUserDTO,
    ResetPasswordDTO,
    ChangePasswordDTO,
    FindUserDTO,
)
from dto.workspace import WorkspaceDTO, WorkspaceIntegrationDTO
from util.helper import mongo_query_builder, get_md5
from dto import FindDTO
from typing import Literal

import requests

listPermissionID = [
    "32ef01739d5ce9e755cb3760386fa414",
    "4769c325adee75fd120907b344865d93",
]
ADMIN_AND_OWNER_PERMISSIONS = [
    "admin",
    "owner"
]


class User(BaseMongoRepository):
    def __init__(self):
        super().__init__()

        self.mongo = Services.mongo()
        # self.worspace_service = Workspace()
        self.collection = self.get_collection(settings.MONGO_COLLECTION_USER)
        self.collection_role = self.get_collection(settings.MONGO_COLLECTION_ROLE)
        self.collection_group = self.get_collection(settings.MONGO_COLLECTION_GROUP)
        self.collection_workspace = self.get_collection(
            settings.MONGO_COLLECTION_WORKSPACE
        )
        self.collection_connection = self.get_collection(
            settings.MONGO_COLLECTION_CONNECTION
        )
        self.collection_connection_group = self.get_collection(
            settings.MONGO_COLLECTION_CONNECTION_GROUP
        )
        self.collection_user_status = self.get_collection(
            settings.MONGO_COLLECTION_USER_STATUS
        )
        self.collection_organization = self.get_collection(
            settings.MONGO_COLLECTION_ORGANIZATION
        )

        self.collection_view = self.get_collection(
            f"v_{settings.MONGO_COLLECTION_USER}"
        )

        self.collection_user_status_view = self.get_collection(
            f"v_{settings.MONGO_COLLECTION_USER_STATUS}"
        )

        self.collection_worksapace_integration_view = self.get_collection(
            settings.MONGO_COLLECTION_USER_WORKSPACE
        )
        self.collection_integration = self.get_collection(
            settings.MONGO_COLLECTION_WORKSPACE_INTEGRATION
        )
        
    def add(self, dto: UserDTO):
        _id = get_md5(f"{dto.email}-{dto.phone}")
        data = self.get_by_id(_id)
        if not data:
            data = dto.dict()
            data["createdAt"] = datetime.now()
            data["workspaceId"] = _id
            print("MASUK AUTO CREATE PERSONAL WORKSPACE")
            self.auto_add_workspace(_id)
            return self.add_or_update_process(data, _id)
        else:
            logger.info(f"User already exist")
            raise Exception(f"User already exist!")

    def update(self, dto: UpdateUserDTO):
        data = self.get_by_id(dto.id)
        if data:
            param_update = UpdateUserDTO(**data).dict()
            dto_dict = {k: v for k, v in dto.dict().items() if v is not None}
            param_update.update(dto_dict)

            if dto_dict.get("password") is None:
                param_update["password"] = None

            if dto_dict.get("email") is None:
                param_update["email"] = None

            return self.add_or_update_process(param_update, dto.id)
        else:
            return f"There is no data with id: {dto.id}"

    def update_profile(self, dto: UpdateUserDTO):
        data = self.get_by_id(dto.id)
        if data:
            param_update = UpdateUserDTO(**data).dict()
            dto_dict = {k: v for k, v in dto.dict().items() if v is not None}
            param_update.update(dto_dict)

            if dto_dict.get("password") is None:
                param_update["password"] = None

            if dto_dict.get("email") is None:
                param_update["email"] = None

            return self.add_or_update_process(param_update, dto.id)

        else:
            return f"There is no data with id: {dto.id}"

    
    def get_by_id(self, _id):
        data = self.collection.find_one({"_id": _id})
        if data:
            group_id = data.get("groupId")
            group_id = [group_id] if group_id else []
            # roles, 
            workspaces, groups = self.get_lookup_data(
                # [data["roleId"]], 
                [data["workspaceId"]], group_id
            )
            data["email"] = censor_email(data["email"])
            data["password"] = "##########"
            data["id"] = data.pop("_id")
            # data["roleDetail"] = roles.get(data["roleId"])
            data["workspaceDetail"] = workspaces.get(data["workspaceId"])
            data["groupDetail"] = groups.get(data.get("groupId", "None"))
            return data
        return {}

    def get_one(self, id: str):
        data = self.collection_view.find_one({"_id": id})
        if data:
            data["id"] = data.pop("_id")
            return data
        return {}

    def get_one_by_username(self, username: str):
        data = self.collection_view.find_one({"username": username})
        if data:
            data["id"] = data.pop("_id")
            return data
        return {}

    def get_user_filter(
        self,
        user_id: str = "",
        user_email: str = "",
        username: str = "",
        widget_id: str = "",
    ):
        _or = []
        _or.append({"_id": user_id}) if user_id else None
        _or.append({"email": user_email}) if user_email else None
        _or.append({"username": username}) if username else None

        if len(_or) < 1:
            raise Exception(
                "atleast this value must be filled : user_id , user_email , username"
            )

        user = self.collection.find_one({"$or": _or})

        if not user:
            raise Exception("User is not exist")

        filter_map = {}

        group = self.collection_group.find_one({"_id": user.get("groupId")})

        filters = []

        if group:
            filters = group.get("filters")
            if filters:
                for i in filters:
                    filter_map[i["key"]] = i

        return {"filters": filters}

    def check_unique(self, check_field: Literal["email", "username", "phone"], value):
        data = self.collection.find_one({check_field: value})
        if data:
            return {
                "status": True,
            }
        return {
            "status": False,
        }

    def reset_password(self, dto: ResetPasswordDTO):
        data = self.collection.find_one({"_id": dto.id})
        if data:
            self.collection.update_one(
                {"_id": dto.id}, {"$set": {"password": encrypt(dto.password)}}
            )
            return data
        else:
            raise Exception("Account is not found!")

    def change_password(self, dto: ChangePasswordDTO):
        account = self.collection.find_one({"_id": dto.id})
        if account:
            if bcrypt.checkpw(
                dto.oldPassword.encode("utf-8"), account["password"].encode("utf-8")
            ):
                self.collection.update_one(
                    {"_id": dto.id}, {"$set": {"password": encrypt(dto.newPassword)}}
                )
                return f"Password for id {dto.id} has been changed"
            raise Exception("Old password is wrong!")
        raise Exception("Account is not found!")

    def add_or_update_process(self, data, _id):
        if "id" in data:
            method = "put"
            endpoint = "api/v1/appUsers/update"
            data.pop("id")
            data.pop("password")
            if "email" in data and not data["email"]:
                old_account = self.collection.find_one({"_id": _id})
                data["email"] = old_account["email"]
            else:
                query_mongo = [{"email": data["email"]}, {"username": data["username"]}]
                if data["phone"]:
                    query_mongo.append({"phone": data["phone"]})
                match_email_account = self.collection.find_one(
                    {"$and": [{"$or": query_mongo}, {"_id": {"$ne": _id}}]}
                )
                if match_email_account:
                    raise Exception("Email, Username or Phone already exists!")
        else:
            method = "post"
            endpoint = "api/v1/appUsers/add"

            data["password"] = encrypt(data["password"])

        data["updatedAt"] = datetime.now()
        self.collection.update_one(
            {"_id": _id},
            {"$set": data},
            upsert=True,
        )
        logger.success(f"{_id} has been inserted.")

        if data.get("email"):
            data["email"] = censor_email(data["email"])

        data["password"] = "##########"
        data["id"] = _id
        return data

    def delete(self, _id):
        self.collection.delete_one({"_id": _id})
        
        return f"{_id} has been deleted."

    def change_status(self, _id, old_password, status="deleted"):
        data = self.collection.find_one({"_id": _id})
        if data:

            if data.get("status", "") == "deleted":
                raise Exception(f"User has been deleted")

            if bcrypt.checkpw(
                old_password.encode("utf-8"), data["password"].encode("utf-8")
            ):
                return self.collection.find_one_and_update(
                    {"_id": _id}, {"$set": {"status": status}}
                )
        else:
            raise Exception(f"User id {_id} is doesn't exists")

    def get_all(self, dto: FindUserDTO):
        query = mongo_query_builder(
            dto, text_type="username,fullname,email", additional_ignore="online"
        )
        if dto.online:
            if "$and" not in query:
                query["$and"] = []
            query["$and"].append(
                {
                    "userStatus.lastActive": {
                        "$gte": datetime.now() - timedelta(minutes=5)
                    }
                }
            )
        data = (
            self.collection_view.find(query)
            .skip((dto.page - 1) * dto.size)
            .limit(dto.size)
            .sort(dto.orderBy, -1 if dto.order.lower() == "desc" else 1)
        )

        data = list(data)

        result = []
        for datum in data:
            datum["id"] = datum.pop("_id")
            result.append(datum)

        return result, self.collection_view.count_documents(query)

    def get_lookup_data(self, all_role_id, all_workspace_id, all_group_id):
        roles = self.collection_role.find({"_id": {"$in": all_role_id}})
        workspaces = self.collection_workspace.find({"_id": {"$in": all_workspace_id}})
        groups = (
            list(self.collection_group.find({"_id": {"$in": all_group_id}}))
            if all_group_id
            else []
        )

        all_connection_group_id = list(
            set(jmespath.search("[*].connectionGroupId", groups))
        )

        connection_groups = list(
            self.collection_connection_group.find(
                {"_id": {"$in": all_connection_group_id}}
            )
        )
        all_connection_id = jmespath.search("[*].connections | []", connection_groups)
        connection_groups = {datum["_id"]: datum for datum in connection_groups}

        connections = self.collection_connection.find(
            {"_id": {"$in": all_connection_id}}
        )
        connections = {datum["_id"]: datum for datum in connections}

        roles = {datum["_id"]: datum for datum in roles}
        workspaces = {datum["_id"]: datum for datum in workspaces}

        group_detail = {}
        for group in groups:
            collection = connection_groups.get(group["connectionGroupId"])
            if collection:
                temp_connections = collection.get("connections", [])
                collection["connections"] = []
                for connection in temp_connections:
                    temp = connections.get(connection)
                    if temp:
                        collection["connections"].append(temp)
            else:
                collection = None
            group["collection"] = collection

            group_detail[group["_id"]] = group
        groups = {datum["_id"]: datum for datum in groups}

        return roles, workspaces, groups

    def import_file(self, contents, created_by, dashboardId):
        df = pd.read_excel(BytesIO(contents))
        df = df.fillna("")
        data = df.to_dict(orient="records")
        all_users = list(self.collection.find({}))
        df_user = pd.DataFrame.from_records(all_users)
        status = dict()
        workspace_integration = {}
        inserted_user = []
        all_data = []
        for datum in data:
            if datum.get("phone"):
                datum["phone"] = str(datum["phone"])

            if datum.get("username"):
                datum["username"] = str(datum["username"])

            additional = datum.get("additional")
            if additional:
                if not isinstance(additional, dict) and isinstance(additional, str):

                    additional_dict = None

                    try:
                        additional_dict = json.loads(additional)
                    except:
                        additional_dict = additional

                    datum["additional"] = additional_dict

            user_dto = UserDTO(**datum)

            user_validation = True

            if datum.get("organizationId") in ["", None] and os.getenv(
                "IS_FUSION_APP"
            ) in ["", None, "false", "False"]:
                user_validation = f"organizationId is required"

            user_dto.createdBy = created_by

            if dashboardId:
                user_dto.dashboardId = dashboardId

            for field in ["email", "username", "phone"]:
                if datum[field] in df_user[field].values:
                    user_validation = f"{field} already exists"
                    break

            # logger.info(user_validation)
            if user_validation is True:
                inserted_user.append(user_dto)
            status[user_dto.username] = user_validation


        # return status
        # ADD USER
        if len(inserted_user) > 0:
            chunks = py_.arrays.chunk(
                inserted_user, int(math.ceil(len(inserted_user) / 10))
            )
            for idx, chunk in enumerate(chunks):

                start_time = time.perf_counter()

                with concurrent.futures.ThreadPoolExecutor() as executor:

                    future_map = {}

                    for user in chunk:
                        future = executor.submit(lambda u=user: self.add(u))
                        future_map[future] = user.username

                    for future in concurrent.futures.as_completed(future_map):
                        var_name = future_map[future]
                        try:
                            value = future.result()
                            logger.info(f"Username {var_name} Success To Insert")
                            status[var_name] = value

                            # if user.workspaceId:
                            #     if not workspace_integration.get(user.workspaceId):
                            #         workspace_integration[user.workspaceId] = [
                            #             value.get("id")
                            #         ]
                            #     else:
                            #         workspace_integration[user.workspaceId].append(
                            #             value.get("id")
                            #         )

                        except Exception as e:
                            status[var_name] = str(e)

                end_time = time.perf_counter()
                logger.info(f"Chunk {idx+1} Complete In {end_time - start_time:.2f} s")

        # if len(workspace_integration) > 0:
        #     for worspace, users in workspace_integration.items():
        #         self.worspace_service.add_integration(
        #             WorkspaceIntegrationDTO(
        #                 invitedBy=created_by,
        #                 listUserId=users,
        #                 permission="67b5fa046e2a4373b2af95225b7983c7",
        #                 workspaceId=worspace,
        #             )
        #         )

        return status

    # * ================== USER STATUS ==================
    def set_user_status(self, dto):
        if dto.id is None:
            raise Exception("id cannot be null !")

        data = dto.dict()
        data["createdAt"] = datetime.now()
        data["lastActive"] = datetime.now()
        return self.add_or_update_user_status_process(data, dto.id)

    def get_user_status_by_id(self, id: str):
        data = self.collection_user_status_view.find_one({"_id": id})
        if data:
            data["id"] = data.pop("_id")
            return data
        return {}

    def add_or_update_user_status_process(self, data, _id):
        if "id" in data:
            data.pop("id")

        data["updatedAt"] = datetime.now()
        self.collection_user_status.update_one(
            {"_id": _id}, {"$set": data}, upsert=True
        )
        logger.success(f"{_id} has been inserted.")

        data["id"] = _id
        return data

    def my_workspace(self, dto: FindDTO, payload):
        permission_id = payload.get("permission_id")
        user_id = payload.get("user_id")
        workspace_integrations = list(
            self.collection_integration.find({"userId": user_id})
        )
        workspace_ids = [
            workspace["workspaceId"] for workspace in workspace_integrations
        ]

        query_workpsace = {"_id": {"$in": workspace_ids}}
        query = mongo_query_builder(dto, text_type="name,description")

        if permission_id in listPermissionID:
            query_workpsace = {
                "$or": [
                    {"personal": {"$ne": True}},
                    {"$and": [{"personal": True}, {"createdBy": user_id}]},
                ]
            }

        if permission_id in ADMIN_AND_OWNER_PERMISSIONS:
            query_workpsace = {
                "$or": [
                    query_workpsace,
                    {
                        "$and": [
                            {"personal": {"$ne": True}},
                        ]
                    },
                    {"$and": [{"personal": True}, {"createdBy": user_id}]},
                ]
            }

        if "$and" not in query:
            query["$and"] = []
        query["$and"].append(query_workpsace)

        data = (
            self.collection_workspace.find(query)
            .skip((dto.page - 1) * dto.size)
            .limit(dto.size)
            .sort(
                [
                    ("personal", -1),
                    (dto.orderBy, -1 if dto.order.lower() == "desc" else 1),
                ]
            )
        )

        data = list(data)
        result = []
        for datum in data:
            member = self.collection_integration.find({"workspaceId": datum["_id"]})
            permission = self.collection_integration.find_one(
                {"workspaceId": datum["_id"], "userId": user_id}
            )
            if permission:
                id_permission = permission["permission"]
            if permission_id in listPermissionID:
                id_permission = permission_id

            member = list(member)

            datum["member"] = len(member)
            datum["permissionId"] = id_permission
            datum["id"] = datum.pop("_id")
            result.append(datum)

        return result, self.collection_workspace.count_documents(query_workpsace)

    def auto_add_workspace(self, userId: str):
        _id = userId
        data = self.get_by_id(_id)
        if not data:
            dto = WorkspaceDTO(
                name="Personal Workspace",
                createdBy=_id,
                personal=True,
                description="",
                image="",
                color="",
                status="",
                organizationId=data.get("organizationId", "") if data else "",
                url="",
            )
            data = dto.dict(exclude_unset=True)
            logger.debug(f"workspace data: {data}")
            data["createdAt"] = datetime.now()

            # ? Add workspace owner to workspace members
            param_member = WorkspaceIntegrationDTO(
                listUserId=[userId],
                workspaceId=_id,
                permission="22298735ce6088c172e8c24dc70c838e",
                invitedBy=data["createdBy"],
            )

            self.auto_add_workspace_integration(param_member)

            return self.add_or_update_process_workspace(data, _id)
        else:
            logger.info(f"workspace already exist")
            raise Exception(f"data workspace already exist!")

    def auto_add_workspace_integration(self, dto: WorkspaceIntegrationDTO):
        data = []
        operations = []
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

    def add_or_update_process_workspace(self, data, _id):
        if "id" in data:
            data.pop("id")

        data["updatedAt"] = datetime.now()
        self.collection_workspace.update_one({"_id": _id}, {"$set": data}, upsert=True)
        logger.success(f"{_id} has been inserted.")

        data["id"] = _id
        return data

    def add_or_update_process_col(self, col, data, _id):
        if "id" in data:
            data.pop("id")

        data["updatedAt"] = datetime.now()
        col.update_one({"_id": _id}, {"$set": data}, upsert=True)
        logger.success(f"{_id} has been inserted.")

        data["id"] = _id
        return data
