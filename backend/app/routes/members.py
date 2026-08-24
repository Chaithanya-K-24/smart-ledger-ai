from fastapi import APIRouter, HTTPException
from app.database import db

router = APIRouter()


# =====================================================
# GET ALL MEMBERS
# =====================================================

@router.get("/members")
def get_members(clubId: str = None):

    query = {}

    if clubId:
        query["clubId"] = clubId

    members = list(
        db.members.find(query, {"_id": 0})
    )

    return members


# =====================================================
# GET SINGLE MEMBER
# =====================================================

@router.get("/members/{member_id}")
def get_member(member_id: str):

    member = db.members.find_one(
        {"id": member_id},
        {"_id": 0}
    )

    if not member:
        raise HTTPException(
            status_code=404,
            detail="Member not found"
        )

    return member


# =====================================================
# ADD MEMBER
# =====================================================

@router.post("/members")
def add_member(member: dict):

    # ---------------------------------------------
    # Generate Member ID
    # mem_001 mem_002 mem_003 ...
    # ---------------------------------------------

    all_members = list(
        db.members.find({}, {"id": 1, "_id": 0})
    )

    numbers = []

    for item in all_members:

        member_id = item.get("id", "")

        if (
            member_id.startswith("mem_")
            and len(member_id) == 7
        ):

            try:
                numbers.append(
                    int(
                        member_id.replace("mem_", "")
                    )
                )

            except:
                pass

    next_number = max(numbers, default=0) + 1

    new_id = f"mem_{str(next_number).zfill(3)}"

    member["id"] = new_id

    # ---------------------------------------------
    # Generate Member Number
    # M-1001 M-1002 M-1003 ...
    # ---------------------------------------------

    all_members = list(
        db.members.find(
            {},
            {"memberId": 1, "_id": 0}
        )
    )

    member_numbers = []

    for item in all_members:

        member_no = item.get("memberId", "")

        if member_no.startswith("M-"):

            try:
                member_numbers.append(
                    int(
                        member_no.replace("M-", "")
                    )
                )

            except:
                pass

    next_member_no = max(
        member_numbers,
        default=1000
    ) + 1

    member["memberId"] = f"M-{next_member_no}"

    # ---------------------------------------------
    # Default Values
    # ---------------------------------------------

    if "pendingAmount" not in member:
        member["pendingAmount"] = 0

    if "amcStatus" not in member:
        member["amcStatus"] = "active"

    if "staffId" not in member:
        member["staffId"] = "staff_001"

    # ---------------------------------------------
    # Save Member
    # ---------------------------------------------

    db.members.insert_one(member)

    return {
        "message": "Member added successfully",
        "id": member["id"],
        "memberId": member["memberId"]
    }


# =====================================================
# UPDATE MEMBER
# =====================================================

@router.put("/members/{member_id}")
def update_member(
    member_id: str,
    updated_member: dict
):

    # Prevent ID changes

    updated_member.pop("id", None)
    updated_member.pop("memberId", None)

    result = db.members.update_one(
        {
            "id": member_id
        },
        {
            "$set": updated_member
        }
    )

    if result.matched_count == 0:

        raise HTTPException(
            status_code=404,
            detail="Member not found"
        )

    return {
        "message": "Member updated successfully"
    }


# =====================================================
# DELETE MEMBER
# =====================================================

@router.delete("/members/{member_id}")
def delete_member(member_id: str):

    result = db.members.delete_one(
        {
            "id": member_id
        }
    )

    if result.deleted_count == 0:

        raise HTTPException(
            status_code=404,
            detail="Member not found"
        )

    return {
        "message": "Member deleted successfully"
    }