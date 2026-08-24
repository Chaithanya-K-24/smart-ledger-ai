from fastapi import APIRouter
from app.database import db

router = APIRouter()

# =========================
# DASHBOARD STATS (simple)
# =========================
@router.get("/api/dashboard/stats")
def dashboard_stats():

    return {
        "totalMembers": db.members.count_documents({}),
        "totalTransactions": db.transaction_histories.count_documents({}),
        "totalClubs": db.clubs.count_documents({})
    }


# =========================
# STATISTICS PAGE (analytics)
# =========================
@router.get("/api/statistics")
def get_statistics():

    members = list(db.members.find({}, {"_id": 0}))

    active_amc = len([m for m in members if m.get("amcStatus") == "active"])
    overdue_amc = len([m for m in members if m.get("amcStatus") == "overdue"])

    pending_members = sorted(
        members,
        key=lambda x: x.get("pendingAmount", 0),
        reverse=True
    )[:5]

    return {
        "activeAMC": active_amc,
        "overdueAMC": overdue_amc,
        "pendingChart": [
            {
                "name": m.get("firstName", ""),
                "amount": m.get("pendingAmount", 0)
            }
            for m in pending_members
        ]
    }