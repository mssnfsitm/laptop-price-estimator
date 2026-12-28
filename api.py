import logging
import time
import uuid
from contextlib import asynccontextmanager
from typing import Annotated, Literal

import pandas as pd
from fastapi import APIRouter, Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from filters import filter_laptops
from pricer import LaptopPricer
from settings import Settings, get_settings
from validation import LaptopValidationError

logging.basicConfig(level=get_settings().log_level)
logger = logging.getLogger(__name__)


class LaptopIn(BaseModel):
    age_years: int = Field(ge=0, le=15)
    ram_gb: int = Field(ge=4, le=128)
    storage_gb: int = Field(ge=64, le=4096)
    brand: Literal["Lenovo", "Dell", "Asus", "HP", "Acer"]
    condition: Literal["good", "worn", "excellent"]


class PriceOut(BaseModel):
    price_pln: float


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.pricer = LaptopPricer.from_path(get_settings().model_path)
    yield


app = FastAPI(lifespan=lifespan)


def check_api_key(
    settings: Annotated[Settings, Depends(get_settings)],
    x_api_key: Annotated[str | None, Header()] = None,
):
    if not settings.api_key or x_api_key != settings.api_key.get_secret_value():
        raise HTTPException(status_code=401, detail="Invalid API key")


router = APIRouter(prefix="/v1", dependencies=[Depends(check_api_key)])


@app.middleware("http")
async def log_requests(request: Request, call_next):
    request_id = uuid.uuid4().hex[:8]
    request.state.request_id = request_id
    start = time.perf_counter()
    response = await call_next(request)
    end = time.perf_counter()
    logger.info(
        "[%s] %s %s -> %s (%.3f s)",
        request_id,
        request.method,
        request.url.path,
        response.status_code,
        end - start,
    )
    response.headers["X-Request-ID"] = request_id
    return response


@app.exception_handler(LaptopValidationError)
async def handle_laptop_error(request: Request, exc: LaptopValidationError):
    return JSONResponse(
        status_code=400,
        content={"error": "invalid_laptop", "detail": str(exc)},
    )


@app.exception_handler(Exception)
async def handle_other_errors(request: Request, exc: Exception):
    logger.error("[%s] Unexpected error", request.state.request_id, exc_info=exc)
    return JSONResponse(
        status_code=500,
        content={"error": "internal_error", "detail": "Something went wrong."},
        headers={"X-Request-ID": request.state.request_id},
    )


@app.exception_handler(HTTPException)
async def handle_http_error(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": "http_error", "detail": exc.detail},
    )


def get_pricer():
    return app.state.pricer


@app.post("/predict", response_model=PriceOut)
def predict(laptop: LaptopIn, pricer: Annotated[LaptopPricer, Depends(get_pricer)]):
    table = pd.DataFrame([laptop.model_dump()])
    result = pricer.price(table)
    price = result["predicted_price_pln"].iloc[0]
    return {"price_pln": round(float(price), 2)}


@router.post("/predict/batch")
def predict_batch(
    laptops: Annotated[list[LaptopIn], Field(min_length=1, max_length=100)],
    pricer: Annotated[LaptopPricer, Depends(get_pricer)],
    min_price: float = 0,
    max_price: float | None = None,
):
    table = pd.DataFrame([laptop.model_dump() for laptop in laptops])
    result = pricer.price(table)
    try:
        result = filter_laptops(result, min_price, max_price)
    except ValueError as err:
        raise HTTPException(status_code=400, detail=str(err))
    prices = [round(float(price), 2) for price in result["predicted_price_pln"]]
    return {"prices": prices}


SUPPORTED_BRANDS = ["Lenovo", "Dell", "Asus", "HP", "Acer"]


@app.get("/brands/{brand}", responses={404: {"description": "Brand not supported"}})
def check_brand(brand: str):
    if brand not in SUPPORTED_BRANDS:
        raise HTTPException(status_code=404, detail="Brand not supported")
    return {"brand": brand, "supported": True}


app.include_router(router)
