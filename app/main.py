"""Shipment tracking API."""

from typing import Annotated, Literal

from fastapi import FastAPI, HTTPException, Path, status
from pydantic import BaseModel, Field

Status = Literal["Pending", "In Transit", "Delivered", "Cancelled"]
ShipmentId = Annotated[str, Path(min_length=1, max_length=40)]


class Shipment(BaseModel):
    shipment_id: str = Field(min_length=1, max_length=40, pattern=r"^[A-Za-z0-9_-]+$")
    origin: str = Field(min_length=1, max_length=100)
    destination: str = Field(min_length=1, max_length=100)
    status: Status = "Pending"


class StatusChange(BaseModel):
    status: Status


app = FastAPI(title="Logistics API", version="1.1.0")

# Kept in memory to keep the focus on the pipeline: a restart clears it,
# and every running copy has its own list. See "Limits" in the README.
shipments: dict[str, Shipment] = {}


def find(shipment_id: str) -> Shipment:
    if shipment_id not in shipments:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Shipment not found")
    return shipments[shipment_id]


@app.get("/health")
def health() -> dict[str, str]:
    """Kubernetes calls this to see whether the container is alive."""
    return {"status": "healthy"}


@app.get("/shipments/")
def list_shipments() -> list[Shipment]:
    return list(shipments.values())


@app.post("/shipments/", status_code=status.HTTP_201_CREATED)
def create_shipment(shipment: Shipment) -> Shipment:
    if shipment.shipment_id in shipments:
        raise HTTPException(status.HTTP_409_CONFLICT, "Shipment ID already exists")
    shipments[shipment.shipment_id] = shipment
    return shipment


@app.get("/shipments/{shipment_id}")
def get_shipment(shipment_id: ShipmentId) -> Shipment:
    return find(shipment_id)


@app.patch("/shipments/{shipment_id}")
def change_status(shipment_id: ShipmentId, change: StatusChange) -> Shipment:
    shipments[shipment_id] = find(shipment_id).model_copy(update={"status": change.status})
    return shipments[shipment_id]
