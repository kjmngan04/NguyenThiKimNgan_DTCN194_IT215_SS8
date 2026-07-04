from fastapi import FastAPI
from pydantic import BaseModel
import re

app = FastAPI()

assets = [
    {
        "id": 1,
        "serial_number": "SN-MAC-01",
        "model": "MacBook Pro M3",
        "stock_available": 5,
        "status": "READY"
    },
    {
        "id": 2,
        "serial_number": "SN-DELL-02",
        "model": "Dell UltraSharp 27",
        "stock_available": 10,
        "status": "READY"
    },
    {
        "id": 3,
        "serial_number": "SN-THINK-03",
        "model": "ThinkPad X1 Carbon",
        "stock_available": 0,
        "status": "REPAIRING"
    }
]

allocations = [
    {
        "id": 1,
        "asset_id": 1,
        "employee_email": "dev.nguyen@company.com",
        "allocated_quantity": 1,
        "start_date": "2026-07-01",
        "duration_months": 12
    }
]

STATUS = ["READY", "ALLOCATED", "REPAIRING", "SCRAPPED"]


class Asset(BaseModel):
    serial_number: str
    model: str
    stock_available: int
    status: str


class Allocation(BaseModel):
    asset_id: int
    employee_email: str
    allocated_quantity: int
    start_date: str
    duration_months: int


@app.post("/assets")
def add_asset(asset: Asset):
    for a in assets:
        if a["serial_number"] == asset.serial_number:
            return {"message": "Serial number already exists"}

    if len(asset.model) < 2 or len(asset.model) > 255:
        return {"message": "Model must be between 2 and 255 characters"}

    if asset.stock_available < 0:
        return {"message": "Stock must be greater than or equal to 0"}

    if asset.status not in STATUS:
        return {"message": "Invalid status"}

    new_asset = asset.dict()
    new_asset["id"] = len(assets) + 1
    assets.append(new_asset)

    return new_asset


@app.get("/assets")
def get_assets(keyword: str = None, status: str = None, min_stock: int = None):
    result = assets

    if keyword:
        result = [
            a for a in result
            if keyword.lower() in a["serial_number"].lower()
            or keyword.lower() in a["model"].lower()
        ]

    if status:
        result = [a for a in result if a["status"] == status]

    if min_stock is not None:
        result = [a for a in result if a["stock_available"] >= min_stock]

    return result


@app.get("/assets/{asset_id}")
def get_asset(asset_id: int):
    for asset in assets:
        if asset["id"] == asset_id:
            return asset
    return {"message": "Asset not found"}


@app.put("/assets/{asset_id}")
def update_asset(asset_id: int, asset: Asset):
    for i in range(len(assets)):
        if assets[i]["id"] == asset_id:

            for a in assets:
                if a["serial_number"] == asset.serial_number and a["id"] != asset_id:
                    return {"message": "Serial number already exists"}

            if len(asset.model) < 2 or len(asset.model) > 255:
                return {"message": "Model must be between 2 and 255 characters"}

            if asset.stock_available < 0:
                return {"message": "Stock must be greater than or equal to 0"}

            if asset.status not in STATUS:
                return {"message": "Invalid status"}

            assets[i] = asset.dict()
            assets[i]["id"] = asset_id
            return assets[i]

    return {"message": "Asset not found"}


@app.delete("/assets/{asset_id}")
def delete_asset(asset_id: int):
    for asset in assets:
        if asset["id"] == asset_id:
            assets.remove(asset)
            return {"message": "Deleted successfully"}

    return {"message": "Asset not found"}


@app.post("/allocations")
def add_allocation(allocation: Allocation):
    asset = None

    for a in assets:
        if a["id"] == allocation.asset_id:
            asset = a
            break

    if asset is None:
        return {"message": "Asset not found"}

    if asset["status"] != "READY":
        return {"message": "Asset is not ready"}

    if allocation.allocated_quantity <= 0:
        return {"message": "Allocated quantity must be greater than 0"}

    if allocation.allocated_quantity > asset["stock_available"]:
        return {"message": "Not enough stock"}

    pattern = r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'
    if re.match(pattern, allocation.employee_email) is None:
        return {"message": "Invalid email"}

    if allocation.duration_months < 1 or allocation.duration_months > 12:
        return {"message": "Duration must be between 1 and 12 months"}

    new_allocation = allocation.dict()
    new_allocation["id"] = len(allocations) + 1
    allocations.append(new_allocation)

    asset["stock_available"] -= allocation.allocated_quantity

    if asset["stock_available"] == 0:
        asset["status"] = "ALLOCATED"

    return new_allocation


@app.get("/allocations")
def get_allocations():
    return allocations