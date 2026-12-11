from contextlib import asynccontextmanager
from typing import Annotated, Literal

import pandas as pd
from fastapi import Depends, FastAPI
from pydantic import BaseModel, Field

from pricer import LaptopPricer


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


def get_pricer():
    return app.state.pricer


@app.post("/predict", response_model=PriceOut)
def predict(laptop: LaptopIn, pricer: Annotated[LaptopPricer, Depends(get_pricer)]):
    table = pd.DataFrame([laptop.model_dump()])
    result = pricer.price(table)
    price = result["predicted_price_pln"].iloc[0]
    return {"price_pln": round(float(price), 2)}
