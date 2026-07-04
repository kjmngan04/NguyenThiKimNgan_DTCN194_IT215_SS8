from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel

app = FastAPI()

carriers = [
    {
        "id": 1,
        "code": "GHN",
        "name": "Giao Hang Nhanh",
        "max_weight_capacity": 5000,
        "status": "ACTIVE"
    },
    {
        "id": 2,
        "code": "GHTK",
        "name": "Giao Hang Tiet Kiem",
        "max_weight_capacity": 3000,
        "status": "ACTIVE"
    },
    {
        "id": 3,
        "code": "VTP",
        "name": "Viettel Post",
        "max_weight_capacity": 10000,
        "status": "SUSPENDED"
    }
]

shipments = [
    {
        "id": 1,
        "carrier_id": 1,
        "order_reference": "ORD-2026-001",
        "total_weight": 4200,
        "dispatch_date": "2026-07-01",
        "shift": "MORNING"
    }
]


class Carrier(BaseModel):
    code: str
    name: str
    max_weight_capacity: int
    status: str


class Shipment(BaseModel):
    carrier_id: int
    order_reference: str
    total_weight: int
    dispatch_date: str
    shift: str


@app.post("/carriers")
def create_carrier(carrier: Carrier):
    for c in carriers:
        if c["code"].lower() == carrier.code.lower():
            return JSONResponse(
                status_code=400,
                content={"message": "Code already exists"}
            )

    if len(carrier.name.strip()) < 3:
        return JSONResponse(
            status_code=400,
            content={"message": "Name must have at least 3 characters"}
        )

    if carrier.max_weight_capacity <= 0:
        return JSONResponse(
            status_code=400,
            content={"message": "Invalid weight capacity"}
        )

    if carrier.status not in ["ACTIVE", "INACTIVE", "SUSPENDED"]:
        return JSONResponse(
            status_code=400,
            content={"message": "Invalid status"}
        )

    new_carrier = carrier.dict()
    new_carrier["id"] = len(carriers) + 1

    carriers.append(new_carrier)

    return new_carrier


@app.get("/carriers")
def get_carriers(keyword: str = None, status: str = None, min_weight: int = None):
    result = carriers

    if keyword:
        result = [
            c for c in result
            if keyword.lower() in c["code"].lower()
            or keyword.lower() in c["name"].lower()
        ]

    if status:
        result = [
            c for c in result
            if c["status"] == status
        ]

    if min_weight:
        result = [
            c for c in result
            if c["max_weight_capacity"] >= min_weight
        ]

    return result


@app.get("/carriers/{carrier_id}")
def get_carrier(carrier_id: int):
    for carrier in carriers:
        if carrier["id"] == carrier_id:
            return carrier

    return JSONResponse(
        status_code=404,
        content={"message": "Carrier not found"}
    )


@app.put("/carriers/{carrier_id}")
def update_carrier(carrier_id: int, data: Carrier):
    for carrier in carriers:
        if carrier["id"] == carrier_id:

            for c in carriers:
                if c["id"] != carrier_id and c["code"].lower() == data.code.lower():
                    return JSONResponse(
                        status_code=400,
                        content={"message": "Code already exists"}
                    )

            if len(data.name.strip()) < 3:
                return JSONResponse(
                    status_code=400,
                    content={"message": "Invalid name"}
                )

            if data.max_weight_capacity <= 0:
                return JSONResponse(
                    status_code=400,
                    content={"message": "Invalid weight"}
                )

            if data.status not in ["ACTIVE", "INACTIVE", "SUSPENDED"]:
                return JSONResponse(
                    status_code=400,
                    content={"message": "Invalid status"}
                )

            carrier["code"] = data.code
            carrier["name"] = data.name
            carrier["max_weight_capacity"] = data.max_weight_capacity
            carrier["status"] = data.status

            return carrier

    return JSONResponse(
        status_code=404,
        content={"message": "Carrier not found"}
    )


@app.delete("/carriers/{carrier_id}")
def delete_carrier(carrier_id: int):
    for carrier in carriers:
        if carrier["id"] == carrier_id:
            carriers.remove(carrier)
            return {"message": "Deleted successfully"}

    return JSONResponse(
        status_code=404,
        content={"message": "Carrier not found"}
    )


@app.post("/shipments")
def create_shipment(shipment: Shipment):
    carrier = None

    for c in carriers:
        if c["id"] == shipment.carrier_id:
            carrier = c
            break

    if carrier is None:
        return JSONResponse(
            status_code=400,
            content={"message": "Carrier not found"}
        )

    if carrier["status"] != "ACTIVE":
        return JSONResponse(
            status_code=400,
            content={"message": "Carrier is not active"}
        )

    if shipment.total_weight <= 0:
        return JSONResponse(
            status_code=400,
            content={"message": "Invalid weight"}
        )

    if shipment.total_weight > carrier["max_weight_capacity"]:
        return JSONResponse(
            status_code=400,
            content={"message": "Weight exceeds capacity"}
        )

    if shipment.shift not in ["MORNING", "AFTERNOON", "NIGHT"]:
        return JSONResponse(
            status_code=400,
            content={"message": "Invalid shift"}
        )

    for s in shipments:
        if (
            s["carrier_id"] == shipment.carrier_id
            and s["dispatch_date"] == shipment.dispatch_date
            and s["shift"] == shipment.shift
        ):
            return JSONResponse(
                status_code=400,
                content={"message": "Carrier already has shipment in this shift"}
            )

    new_shipment = shipment.dict()
    new_shipment["id"] = len(shipments) + 1

    shipments.append(new_shipment)

    return new_shipment


@app.get("/shipments")
def get_shipments():
    return shipments