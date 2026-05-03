---
name: database-and-services
description: "FastAPI backend template (be-python) conventions for the service and repository layers. Covers the BaseMongoRepository pattern, interacting with MongoDB and Redis, and structuring business logic. Use when creating or modifying services, performing database queries, or managing data persistence."
---

# FastAPI Backend Database & Services (be-python template)

## Overview

This skill outlines the conventions for the service and data access layers in the `be-python` FastAPI template. It focuses on the repository pattern implemented via `BaseMongoRepository`, interaction with MongoDB and Redis, and the overall structure of business logic.

## When to use this skill

- Creating a new service for a new domain/module.
- Adding, modifying, or deleting business logic in an existing service.
- Interacting with the MongoDB database (queries, aggregations, etc.).
- Using Redis for caching, session storage, or other purposes.
- Understanding how to translate `FindDTO` into a MongoDB query.

## Key Files and Components

- **`service/`**: This directory contains the business logic for each module, typically in a class that inherits from `BaseMongoRepository`.
- **`service/__init__.py`**: Defines `BaseMongoRepository`, which provides a foundational structure for services, including database client injection.
- **`util/mongo.py`**: Contains the `Mongo` class, a singleton wrapper around the `motor` async MongoDB driver. It manages the connection pool and provides access to database collections.
- **`util/redis.py`**: Contains the `Redis` class, a singleton for managing the Redis connection pool.
- **`util/helper.py`**: Includes `mongo_query_builder`, a crucial utility for converting `FindDTO` objects into MongoDB query filters.
- **`models/`**: While primarily for response shapes, the models defined here are what services return to the routers.

## The Service and Repository Pattern

The template uses a repository pattern where each service class acts as a repository for a specific domain.

- **Inheritance**: Services inherit from `BaseMongoRepository`. This base class can be extended to provide common functionalities, such as injecting database clients.
- **Initialization**: The `__init__` method of a service typically takes a `db_client` as an argument, which is an instance of the `Mongo` class. This promotes dependency injection and testability.
- **Collection Access**: Inside a service, you get access to a MongoDB collection using `self.get_collection(collection_name)`. Collection names should be sourced from the `settings` object (e.g., `settings.MONGO_COLLECTION_USERS`) rather than being hardcoded.

### Example: A `UserService`

```python
# In service/user.py
from . import BaseMongoRepository
from config import settings
from dto.user import UserDTO, UpdateUserDTO
from util.mongo import Mongo

class UserService(BaseMongoRepository):
    def __init__(self, db_client: Mongo):
        super().__init__(db_client)
        self.collection = self.get_collection(settings.MONGO_COLLECTION_USERS)

    async def create_user(self, user_dto: UserDTO):
        # Business logic to create a user
        user_dict = user_dto.dict()
        result = await self.collection.insert_one(user_dict)
        return result.inserted_id

    async def get_user_by_id(self, user_id: str):
        # Logic to fetch a user
        return await self.collection.find_one({"_id": user_id})
```

## Querying Data with `FindDTO`

For `get-all` endpoints that support pagination, sorting, and filtering, the template uses a standardized `FindDTO`. The `mongo_query_builder` utility is key to this workflow.

### Workflow for `get-all`

1.  **DTO at Boundary**: The router receives a `FindDTO` (or a subclass of it) in the request body.
2.  **Pass to Service**: The router passes this DTO to the corresponding service's `get_all` method.
3.  **Build Query**: The service uses `mongo_query_builder` to convert the `FindDTO` into a MongoDB filter dictionary.
    - `search` and `search_by` fields are converted into a text search (`$text`) or regex searches on specified fields.
    - `filters` are converted into an `$and` or `$or` query.
    - `workspaceId` and `organizationId` are added as exact match filters.
4.  **Execute Query**: The service executes the query using `find()`, applies sorting with `sort()`, pagination with `skip()` and `limit()`, and gets the total count for the pagination metadata.
5.  **Return Data and Count**: The service returns a tuple of `(data, count)` to the router.

### Example: `get_all` in a Service

```python
# In a service class
from util.helper import mongo_query_builder
from dto import FindDTO

async def get_all(self, find_dto: FindDTO):
    query = mongo_query_builder(
        find_dto,
        # You can specify which fields are searchable
        search_by_fields=["name", "description"]
    )

    # Get total count for pagination
    count = await self.collection.count_documents(query)

    # Apply sorting and pagination
    cursor = self.collection.find(query).sort(
        find_dto.orderBy, 1 if find_dto.order == "asc" else -1
    ).skip(
        (find_dto.page - 1) * find_dto.size
    ).limit(find_dto.size)

    data = await cursor.to_list(length=find_dto.size)

    return data, count
```

## Using Redis

The `Redis` utility class provides a simple way to interact with a Redis server. It's used for:

- **Session Management**: Storing the active JWT for single-login enforcement.
- **Caching**: Caching results from expensive operations or external API calls (e.g., email deliverability checks in `dto/auth.py`).
- **Rate Limiting**: The `middleware/rate_limiter.py` uses Redis to track request counts.

### Example: Using the Redis Client

```python
from util.redis import Redis

redis_client = Redis().client

# Set a value
await redis_client.set("my_key", "my_value", ex=3600) # Expires in 1 hour

# Get a value
value = await redis_client.get("my_key")
```

## Checklist: Creating a New Service

1.  Create a new file `service/<module>.py`.
2.  Define a class `<Module>Service` that inherits from `BaseMongoRepository`.
3.  In the `__init__` method, call `super().__init__(db_client)` and initialize the required collection(s) using `self.get_collection()`.
4.  Implement the business logic methods (`create`, `update`, `delete`, `get_one`, `get_all`, etc.).
5.  For `get_all`, use `mongo_query_builder` to handle filtering, sorting, and pagination.
6.  Ensure all database interactions are asynchronous (use `await`).
7.  Define any new collection names in `.env` and `config/base.py` and reference them via the `settings` object.
8.  Instantiate your new service in the corresponding router, passing the database client.
