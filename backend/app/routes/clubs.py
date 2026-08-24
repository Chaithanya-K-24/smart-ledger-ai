from fastapi import APIRouter, HTTPException
from app.database import db

router = APIRouter()


# =========================
# GET ALL CLUBS
# =========================

@router.get("/clubs")
def get_clubs():

    clubs = list(
        db.clubs.find({}, {"_id": 0})
    )

    return clubs


# =========================
# ADD CLUB
# =========================

@router.post("/clubs")
def add_club(club: dict):

    existing_club = db.clubs.find_one(
        {"title": club.get("title")}
    )

    if existing_club:

        raise HTTPException(
            status_code=400,
            detail="Club already exists"
        )

    total_clubs = db.clubs.count_documents({})

    club["id"] = f"club_{total_clubs + 1:03d}"

    db.clubs.insert_one(club)

    return {
        "message": "Club added successfully"
    }


# =========================
# GET SINGLE CLUB
# =========================

@router.get("/clubs/{club_id}")
def get_club(club_id: str):

    club = db.clubs.find_one(
        {"id": club_id},
        {"_id": 0}
    )

    if not club:

        raise HTTPException(
            status_code=404,
            detail="Club not found"
        )

    return club


# =========================
# UPDATE CLUB
# =========================

@router.put("/clubs/{club_id}")
def update_club(
    club_id: str,
    updated_club: dict
):

    result = db.clubs.update_one(
        {"id": club_id},
        {"$set": updated_club}
    )

    if result.matched_count == 0:

        raise HTTPException(
            status_code=404,
            detail="Club not found"
        )

    return {
        "message": "Club updated successfully"
    }


# =========================
# DELETE CLUB
# =========================

@router.delete("/clubs/{club_id}")
def delete_club(club_id: str):

    result = db.clubs.delete_one(
        {"id": club_id}
    )

    if result.deleted_count == 0:

        raise HTTPException(
            status_code=404,
            detail="Club not found"
        )

    return {
        "message": "Club deleted successfully"
    }