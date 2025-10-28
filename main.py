from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from database import create_db_and_tables
from routers.account import account_router
from routers.auth import auth_router
from routers.user import user_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Run once at application startup."""
    # initialize DB and create tables
    create_db_and_tables()
    yield


app = FastAPI(title="Eagle Bank API", lifespan=lifespan)

app.include_router(auth_router)
app.include_router(user_router)
app.include_router(account_router)


def main():
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )


if __name__ == "__main__":
    main()
