from datetime import date
from typing import Annotated

from fastapi import FastAPI, Path
from fastapi.params import Depends, Body, Query
from starlette.status import HTTP_404_NOT_FOUND
from pydantic import BaseModel


class CarInput(BaseModel):
    car: str
    model: str
    year: int
    mileage: int


class CarOutput(CarInput):
    id: int
    created_at: date


db = {}


def get_db():
    yield db


app = FastAPI()


@app.get("/car/{car_id}")
async def read_car_by_id(
    car_id: Annotated[int, Path(ge=1)], _db: Annotated[dict, Depends(get_db)]
) -> CarOutput:
    try:
        car = db.get(car_id)
        if car:
            return {"car": car}
    except:
        raise HTTP_404_NOT_FOUND


@app.post("/car")
async def add_cars(car_list: list[CarInput], _db: Annotated[dict, Depends(get_db)]):
    ids = []
    for car in car_list:
        try:
            model = db.append(CarInput.model_validate(car))
            ids.append(model.id)
            print("car added to db")
        except Exception as e:
            print(f"{e}")

    return {"created_ids": ids}


@app.patch("/car/{car_id}")
async def change_car_parameters(
    car_id: Annotated[int, Path(ge=1)],
    column: Annotated[str, Query(min_length=1)],
    new_value: Annotated[str, Query(min_length=1)],
    _db: Annotated[dict, Depends(get_db)],
):

    try:
        car = db.get(car_id)
        car.column = new_value
        db.update(car)

        return {"car_id": car_id, "update_status": "completed"}
    except Exception as e:
        print(f"{e}")
        return {"car_id": car_id, "update_status": "fail"}


@app.delete("/car/{car_id}")
async def delete_car(
    car_id: Annotated[int, Path(ge=1)], _db: Annotated[dict, Depends(get_db)]
):
    try:
        car = db.delete(car_id)
        return {"car_id": car_id, "delete_status": "completed"}
    except Exception as e:
        print(f"{e}")
        return {"car_id": car_id, "delete_status": "fail"}
