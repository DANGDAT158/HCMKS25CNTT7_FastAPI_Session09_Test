from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from datetime import datetime

app = FastAPI(
    title="Cinema ticket booking API",
    version="1.0.0"
)

now = datetime.now()
date_time = now.strftime("%Y-%m-%dT%H:%M:%SZ")

tickets_db = [
    {"id": 1, "movie_name": "Doctor Strange 3", "room_code": "IMAX-01", "quantity": 2, "status": "confirmed", "created_at": "2026-07-01T19:00:00Z"},
    {"id": 2, "movie_name": "Avatar 3", "room_code": "PREMIUM-02", "quantity": 1, "status": "confirmed", "created_at": "2026-07-01T20:15:00Z"}
]

class TicketCreate(BaseModel):
    movie_name: str = Field(..., min_length=1)
    room_code: str = Field(..., min_length=1)
    quantity: int = Field(..., ge=1, le=10)


@app.get("/tickets", status_code=200)
def get_tickets():
    return{
        "statusCode": 200,
        "message": "Lấy danh sách vé thành công!",
        "data": tickets_db,
        "error": None,
        "timestamp": date_time,
        "path": "/tickets"
    }

@app.post("/tickets", status_code=status.HTTP_201_CREATED)
def create_ticket(ticket: TicketCreate):

    for item in tickets_db:
        if (
            item["movie_name"].lower() == ticket.movie_name.lower()
            and item["room_code"].lower() == ticket.room_code.lower()
        ):
            raise HTTPException(
                status_code=400,
                detail={
                    "statusCode": 400,
                    "message": "Lỗi: Vé xem phim tại phòng chiếu này đã được đặt!",
                    "data": None,
                    "error": "ERR-CINE-01: Ticket conflict for movie and room combination.",
                    "timestamp": date_time,
                    "path": "/tickets"
                }
            )

    new_ticket = {
        "id": max(ticket["id"] for ticket in tickets_db) + 1 if tickets_db else 1,
        "movie_name": ticket.movie_name,
        "room_code": ticket.room_code,
        "quantity": ticket.quantity,
        "status": "confirmed",
        "created_at": date_time
    }

    tickets_db.append(new_ticket)

    return {
        "statusCode": 201,
        "message": "Đặt vé thành công!",
        "data": new_ticket,
        "error": None,
        "timestamp": date_time,
        "path": "/tickets"
    }

@app.delete("/tickets/{ticket_id}")
def delete_ticket(ticket_id: int):

    for ticket in tickets_db:
        if ticket["id"] == ticket_id:
            tickets_db.remove(ticket)

            return {
                "statusCode": 200,
                "message": "Hủy vé thành công!",
                "data": None,
                "error": None,
                "timestamp": date_time,
                "path": "/tickets/1"
            }

    raise HTTPException(
        status_code=404,
        detail={
            "statusCode": 404,
            "message": "Lỗi: Không tìm thấy mã vé yêu cầu!",
            "data": None,
            "error": "ERR-CINE-02: Ticket ID does not exist.",
            "timestamp": date_time,
            "path": "/tickets/99"
        }
    )