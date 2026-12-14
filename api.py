from contextlib import asynccontextmanager
from typing import Annotated, Literal

import pandas as pd
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from pricer import LaptopPricer
from validation import LaptopValidationError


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
    app.state.pricer = LaptopPricer.from_path("laptop_model.joblib")
    yield


app = FastAPI(lifespan=lifespan)


@app.exception_handler(LaptopValidationError)
async def handle_laptop_error(request: Request, exc: LaptopValidationError):
    return JSONResponse(
        status_code=400,
        content={"error": "invalid_laptop", "detail": str(exc)},
    )


@app.exception_handler(Exception)
async def handle_other_errors(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"error": "internal_error", "detail": "Something went wrong."},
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


SUPPORTED_BRANDS = ["Lenovo", "Dell", "Asus", "HP", "Acer"]


@app.get("/brands/{brand}", responses={404: {"description": "Brand not supported"}})
def check_brand(brand: str):
    if brand not in SUPPORTED_BRANDS:
        raise HTTPException(status_code=404, detail="Brand not supported")
    return {"brand": brand, "supported": True}
