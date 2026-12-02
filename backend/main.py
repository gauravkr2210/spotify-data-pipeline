
import time
from uuid import uuid4

from fastapi import Depends
from backend.security import verify_api_key

from fastapi import FastAPI, Request

from fastapi.responses import JSONResponse

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from src.database import get_engine
from src.utils import setup_logger

from backend.schemas import (
    ApplicationResponse,
    HealthResponse
)

from backend.routers import (
    tracks,
    artists,
    analytics,
    monitoring
)


logger = setup_logger()


app = FastAPI(

    title="Spotify Music Analytics API",

    description=(
        "REST API for the Spotify music "
        "data engineering and analytics platform."
    ),

    version="1.0.0"

)


# =========================================
# REQUEST LOGGING MIDDLEWARE
# =========================================

@app.middleware("http")

async def log_requests(

    request: Request,

    call_next

):

    request_id = str(uuid4())

    start_time = time.perf_counter()

    try:

        response = await call_next(request)

    except Exception:

        logger.exception(

            f"Request failed | "
            f"request_id={request_id} | "
            f"path={request.url.path}"

        )

        response = JSONResponse(

            status_code=500,

            content={
                "detail": "Internal server error"
            }

        )

    duration = (
        time.perf_counter() - start_time
    ) * 1000

    response.headers["X-Request-ID"] = request_id

    response.headers["X-Response-Time-MS"] = (
        f"{duration:.2f}"
    )

    logger.info(

        f"request_id={request_id} | "

        f"method={request.method} | "

        f"path={request.url.path} | "

        f"status={response.status_code} | "

        f"duration_ms={duration:.2f}"

    )

    return response


# =========================================
# DATABASE ERROR HANDLER
# =========================================

@app.exception_handler(SQLAlchemyError)

async def database_error_handler(

    request: Request,

    error: SQLAlchemyError

):

    logger.error(

        "Database operation failed",

        exc_info=error

    )

    return JSONResponse(

        status_code=500,

        content={

            "detail": "Database operation failed"

        }

    )


# =========================================
# APPLICATION ROOT
# =========================================

@app.get(
    "/",
    response_model=ApplicationResponse
)

def root():

    return {

        "application": "Spotify Music Analytics API",

        "version": "1.0.0",

        "status": "running"

    }


# =========================================
# HEALTH CHECK
# =========================================

@app.get(
    "/health",
    response_model=HealthResponse
)

def health_check():

    try:

        with get_engine().connect() as connection:

            connection.execute(
                text("SELECT 1")
            )

        return {

            "status": "healthy",

            "database": "connected"

        }

    except SQLAlchemyError:

        logger.exception(
            "Database health check failed"
        )

        return JSONResponse(

            status_code=503,

            content={

                "status": "unhealthy",

                "database": "disconnected"

            }

        )


# =========================================
# REGISTER ROUTERS
# =========================================

app.include_router(
    tracks.router,
    dependencies=[Depends(verify_api_key)]
)

app.include_router(
    artists.router,
    dependencies=[Depends(verify_api_key)]
)

app.include_router(
    analytics.router,
    dependencies=[Depends(verify_api_key)]
)

app.include_router(
    monitoring.router,
    dependencies=[Depends(verify_api_key)]
)