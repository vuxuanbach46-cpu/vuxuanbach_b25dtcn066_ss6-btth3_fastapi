from fastapi import FastAPI, status, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Literal

app = FastAPI()

rooms = [
    {
        "id": 1,
        "code": "R101",
        "name": "Room 101",
        "capacity": 30,
        "status": "AVAILABLE",
    },
    {
        "id": 2,
        "code": "R102",
        "name": "Room 102",
        "capacity": 20,
        "status": "AVAILABLE",
    },
    {
        "id": 3,
        "code": "R103",
        "name": "Room 103",
        "capacity": 40,
        "status": "MAINTENANCE",
    },
]
room_bookings = [
    {
        "id": 1,
        "room_id": 1,
        "class_name": "Python Basic",
        "student_count": 25,
        "date": "2026-07-01",
        "slot": "MORNING",
    }
]


class room_format(BaseModel):
    code: str = Field(...)
    name: str = Field(...)
    capacity: float = Field(gt=0)
    status: Literal["AVAILABLE", "IN_USE", "MAINTENANCE"]


class room_booking_format(BaseModel):
    room_id: int
    class_name: str = Field(..., min_length=1)
    student_count: int = Field(..., gt=0)
    date: str
    slot: Literal["MORNING", "AFTERNOON", "EVENING"]


@app.get("/rooms")
def get_room():
    return rooms


@app.get("/rooms/{room_id}")
def get_detail_room(room_id: int):
    find_room = next((v for v in rooms if v["id"] == room_id), None)

    if find_room is None:
        raise HTTPException(status_code=404, detail="Không tồn tại id_room")

    return {"message": "kết quả tìm kiếm", "data": find_room}


@app.get("/room-bookings")
def get_room_booking():
    return room_bookings


@app.post("/rooms")
def create_room(new_room: room_format):
    duplicate_code = next(
        (v for v in rooms if v["code"].lower() == new_room.code.lower()), None
    )
    if duplicate_code is not None:
        raise HTTPException(status_code=404, detail="Mã phòng đã tồn tại")

    room = {
        "id": max(v["id"] for v in rooms) + 1 if rooms else 1,
        **new_room.model_dump(),
    }

    rooms.append(room)

    return {"mess": "Thêm thành công"}


@app.put("/rooms/{room_id}")
def update_room(room_id: int, update_room: room_format):
    find = next((i for i, v in enumerate(rooms) if v["id"] == room_id), None)
    if find is None:
        raise HTTPException(status_code=404, detail="Mã id không tồn tại !!")

    # ngoại trừ trường hợp code của nó báo bị trùng
    duplicate = next(
        (
            v
            for v in rooms
            if v["code"].lower() == update_room.code.lower() and v["id"] != room_id
        ),
        None,
    )
    if duplicate:
        raise HTTPException(status_code=404, detail="Mã code đã tồn tại")

    room = {"id": room_id, **update_room.model_dump()}

    rooms[find] = room

    return {"mes": "Cập nhật thành công"}


@app.delete("/rooms/{room_id}")
def delete_room(room_id: int):
    find = next((i for i, v in enumerate(rooms) if v["id"] == room_id), None)
    if find is None:
        raise HTTPException(status_code=404, detail="Mã id không tồn tại !!")

    rooms.pop(find)

    return {"mes": "Xóa phòng thành công"}


@app.post("/room-bookings", status_code=201)
def create_booking(booking: room_booking_format):

    room = next((r for r in rooms if r["id"] == booking.room_id), None)

    if room is None:
        raise HTTPException(404, "Room not found")

    if room["status"] != "AVAILABLE":
        raise HTTPException(400, "Room is not available")

    if booking.student_count > room["capacity"]:
        raise HTTPException(400, "Student count exceeds room capacity")

    duplicate = next(
        (
            b
            for b in room_bookings
            if b["room_id"] == booking.room_id
            and b["date"] == booking.date
            and b["slot"] == booking.slot
        ),
        None,
    )

    if duplicate:
        raise HTTPException(400, "Room already booked for this date and slot")

    new_booking = {
        "id": max([b["id"] for b in room_bookings], default=0) + 1,
        **booking.model_dump(),
    }

    room_bookings.append(new_booking)

    return {"message": "Booking created successfully", "data": new_booking}
