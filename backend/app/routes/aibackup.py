from fastapi import APIRouter, HTTPException
from app.database import db
from app.utils.groq_ai import generate_ai_reply
from fastapi import Depends
from app.middleware.auth import verify_token

from app.vector_db.faiss_store import (
    add_documents,
    search_documents
)

router = APIRouter()


# =====================================================
# MEMBER FINDER FUNCTION
# =====================================================

def find_member_from_message(message, club_id):

    lower_message = message.lower()

    members = list(
        db.members.find(
            {
                "clubId": club_id
            },
            {
                "_id": 0
            }
        )
    )

    for member in members:

        member_id = str(
            member.get("id", "")
        ).lower()

        member_no = str(
            member.get("memberNo", "")
        ).lower()
         
        first_name = str(
            member.get("firstName", "")
        ).lower()

        last_name = str(
            member.get("lastName", "")
        ).lower()

        full_name = (
            first_name + " " + last_name
        ).strip()

        member_no_digits = (
             member_no.replace("m-", "")
            .replace("m", "")
        )   

        if member_no_digits and member_no_digits in lower_message:
            return member

        if f"member {member_no_digits}" in lower_message:
            return member

        if member_id and member_id in lower_message:
            return member

        if member_no and member_no in lower_message:
            return member

        if full_name and full_name in lower_message:
            return member

        if first_name and first_name in lower_message:
            return member

    return None

# =====================================================
# SMART MEMBER SEARCH
# =====================================================

def smart_find_member(message, club_id):

    lower = message.lower()

    members = list(
        db.members.find(
            {
                "clubId": club_id
            },
            {
                "_id": 0
            }
        )
    )

    # -----------------------------
    # Exact Match First
    # -----------------------------

    for member in members:

        member_id = str(
            member.get("id", "")
        ).lower()

        member_no = str(
            member.get("memberNo", "")
        ).lower()

        first = str(
            member.get("firstName", "")
        ).lower()

        last = str(
            member.get("lastName", "")
        ).lower()

        full = f"{first} {last}".strip()

        member_no_digits = (
            member_no.replace("m-", "")
            .replace("m", "")
        )

        # mem_001
        if member_id == lower or member_id in lower.split():
            return member

        # M-001
        if member_no == lower or member_no in lower.split():
            return member

        # 001
        if member_no_digits and (
            member_no_digits == lower
            or member_no_digits in lower.split()
        ):
            return member

        # full name
        if full and full == lower:
            return member

    # -----------------------------
    # Partial Name Search
    # -----------------------------

    matched = []

    for member in members:

        first = str(
            member.get("firstName", "")
        ).lower()

        last = str(
            member.get("lastName", "")
        ).lower()

        full = f"{first} {last}".strip()

        if full and full in lower:
            matched.append(member)
            continue

        if first and first in lower:
            matched.append(member)
            continue

        if last and last in lower:
            matched.append(member)

    if len(matched) == 1:
        return matched[0]

    if len(matched) > 1:
        return matched

    # -----------------------------
    # Fuzzy / Typo Match
    # Handles misspellings like "jhon" → "John"
    # Uses character overlap scoring
    # -----------------------------

    words = lower.split()

    best_score = 0
    best_member = None

    for member in members:

        first = str(member.get("firstName", "")).lower()
        last  = str(member.get("lastName",  "")).lower()

        for word in words:

            if len(word) < 3:
                continue

            for name in [first, last]:

                if not name or len(name) < 3:
                    continue

                # Simple overlap: how many chars of word are in name
                shorter = word if len(word) <= len(name) else name
                longer  = name if len(word) <= len(name) else word

                common = sum(1 for c in shorter if c in longer)
                score  = common / max(len(shorter), len(longer))

                # Also require first char to match (avoids false positives)
                if score >= 0.75 and word[0] == name[0]:

                    if score > best_score:
                        best_score = score
                        best_member = member

    return best_member

# =====================================================
# QUERY INTENT DETECTOR
# =====================================================

def detect_query_intent(message):

    text = message.lower()

    intents = {

        "pending": [
            "pending",
            "balance",
            "due",
            "dues",
            "outstanding",
            "remaining",
            "how much pending",
            "pending amount",
            "balance left"
        ],

        "received": [
            "received",
            "paid",
            "payment",
            "amount received",
            "total received",
            "total paid",
            "how much paid",
            "collection from"
        ],

        "transactions": [
            "transaction",
            "transactions",
            "history",
            "payment history",
            "recent payment",
            "recent transaction"
        ],

        "highest_pending": [
            "highest pending",
            "maximum pending",
            "top pending"
        ],

        "lowest_pending": [
            "lowest pending",
            "minimum pending"
        ],

        "staff_collection": [
            "staff collection",
            "collection by staff",
            "total collection by staff",
            "how much collected by staff",
            "staff total"
        ],

        "club_collection": [
            "club collection",
            "total collection of club",
            "club revenue"
        ]

    }

    for intent, keywords in intents.items():

        for word in keywords:

            if word in text:

                return intent

    return None


# =====================================================
# AI MEMBER TRANSACTION SUMMARY
# =====================================================

@router.post("/api/ai/transaction-summary")
def transaction_summary(
    data: dict,
    user=Depends(verify_token)
):

    member_id = data.get("memberId")
    club_id = data.get("clubId")

    # Find Member
    member = db.members.find_one(
        {
            "id": member_id,
            "clubId": club_id
        },
        {"_id": 0}
    )

    if not member:
        raise HTTPException(
            status_code=404,
            detail="Member not found"
        )

    # Get Transactions
    transactions = list(
        db.transaction_histories.find(
            {
                "memberId": member_id,
                "clubId": club_id
            },
            {"_id": 0}
        ).sort("createdDate", 1)
    )

    # Total Received
    total_received = sum(
        txn.get("receivedAmount", 0)
        for txn in transactions
    )

    # Latest Balance
    latest_balance = (
        transactions[-1].get("balanceAmount", 0)
        if transactions else 0
    )

    # Transaction Count
    transaction_count = len(transactions)

    # Last Payment Date

    last_payment_date = None

    if transactions:

        raw_date = transactions[-1].get("createdDate")

        if raw_date:

            try:

                if isinstance(raw_date, str):

                    last_payment_date = raw_date[:10]

                else:

                    last_payment_date = raw_date.strftime("%Y-%m-%d")

            except Exception:

                last_payment_date = str(raw_date)[:10]

    # Payment Status Counts
    payment_status_counts = {}

    for txn in transactions:

        status = txn.get("paymentStatus", "unknown")

        payment_status_counts[status] = (
            payment_status_counts.get(status, 0) + 1
        )

    # Latest Transaction Type
    latest_transaction_type = (
        transactions[-1].get("types", "")
        if transactions else ""
    )

    latest_payment_status = (
        transactions[-1].get("paymentStatus", "")
        if transactions else ""
    )

    # AI Summary
    summary = (
        f"Member {member['firstName']} {member['lastName']} "
        f"has Rs. {latest_balance} balance pending. "
        f"Received Rs. {total_received} in "
        f"{transaction_count} transactions. "
        f"Last payment was a "
        f"{latest_payment_status} "
        f"{latest_transaction_type} transaction "
        f"on {last_payment_date}."
    )

    return {

        "memberId": member["id"],

        "memberName":
            f"{member['firstName']} "
            f"{member['lastName']}",

        "stats": {

            "totalReceived":
                total_received,

            "latestBalance":
                latest_balance,

            "transactionCount":
                transaction_count,

            "paymentStatusCounts":
                payment_status_counts,

            "lastPaymentDate":
                last_payment_date
        },

        "summary": summary
    }


# =====================================================
# KNOWLEDGE INGEST
# =====================================================

@router.post("/api/ai/knowledge/ingest")
def ingest_knowledge():

    docs = list(
        db.knowledge_documents.find(
            {},
            {"_id": 0}
        )
    )

    add_documents(docs)

    return {
        "message": "Knowledge documents ingested successfully",
        "count": len(docs)
    }


# =====================================================
# AI TRANSACTION CHAT
# =====================================================

@router.post("/api/ai/transaction-chat")
def transaction_chat(
    data: dict,
    user=Depends(verify_token)
):

    message = data.get("message", "")
    club_id = data.get("clubId")

    transactions = []
    members = []

    lower_message = message.lower()

    intent = detect_query_intent(message)

    print("USER MESSAGE:", lower_message)
    print("INTENT:", intent)
    
    # =================================================
    # ALLOWED SMART LEDGER QUERIES ONLY
    # =================================================

    allowed_keywords = [
        "member",
        "mem_",
        "transaction",
        "transactions",
        "payment",
        "payments",
        "balance",
        "pending",
        "received",
        "amc",
        "club",
        "club_",
        "staff",
        "staff_",
        "renewal",
        "highest",
        "lowest",
        "latest",
        "overdue",
        "invoice",
        "slip",
        "cash",
        "upi",
        "collection",
        "total collection",
        "overall collection",
        "revenue",
        "today",
        "this month",
        "outstanding",
        "dues",
        "gst",
        "txn-",
        "sl-",
        "inv-"
    ]

    if not any(
        keyword in lower_message
        for keyword in allowed_keywords
    ):
        return {
            "question": message,
            "aiReply": (
                "Sorry, I am Smart Ledger AI. "
                "I can only answer questions related to "
                "members, transactions, payments, balances, "
                "AMC status, clubs, and ledger reports."
            )
        }

    # =================================================
    # PARTIAL PAYMENTS
    # =================================================

    if "partial" in lower_message:

        transactions = list(
            db.transaction_histories.find(
                {
                    "paymentStatus": "partial",
                    "clubId": club_id
                },
                {"_id": 0}
            )
        )
    

        lines = []

        for txn in transactions[:20]:

            member = db.members.find_one(
                {"id": txn["memberId"]},
                {"_id": 0}
            )

            member_name = (
                f"{member.get('firstName', '')} "
                f"{member.get('lastName', '')}"
                if member else txn["memberId"]
            )

            lines.append(
                f"Invoice {txn.get('invoiceNo', '-')}: "
                f"{member_name} has received Rs. "
                f"{txn.get('receivedAmount', 0)} and has a "
                f"pending balance of Rs. "
                f"{txn.get('balanceAmount', 0)}."
            )

        return {
            "question": message,
            "aiReply": (
                f"Found {len(transactions)} partial transactions.\n\n"
                + "\n\n".join(lines)
            ),
            "transactionResults": transactions
        }

    # =================================================
    # COMPLETED PAYMENTS
    # =================================================

    elif "completed" in lower_message:

        transactions = list(
            db.transaction_histories.find(
                {
                    "paymentStatus": "completed",
                    "clubId": club_id
                },
                {"_id": 0}
            )
        )

    # =================================================
    # LATEST TRANSACTIONS
    # =================================================

    elif "latest" in lower_message:

        transactions = list(
            db.transaction_histories.find(
                {
                    "clubId": club_id
                },
                {"_id": 0}
            ).sort("createdDate", -1).limit(5)
        )

    


    # =================================================
    # HIGH BALANCE MEMBERS  ← FIX 1: added "high balance"
    # =================================================

    elif (

        "greater than" in lower_message
        or "balance greater than" in lower_message
        or "high balance" in lower_message
        or "above" in lower_message

    ) and (

        "pending" in lower_message
        or "balanceamount" in lower_message
        or "balance amount" in lower_message
        or "pendingamount" in lower_message
        or "pending amount" in lower_message
        or "balance" in lower_message

    ):

        print("GREATER THAN / HIGH BALANCE BLOCK HIT")
        print("MESSAGE:", lower_message)

        import re

        match = re.search(r"(\d+)", lower_message)

        # Default threshold for "high balance" with no number = 10000
        amount = int(match.group(1)) if match else 10000

        print("AMOUNT:", amount)

        members = list(

            db.members.find(
                {
                    "clubId": club_id,
                    "pendingAmount": {
                        "$gt": amount
                    }
                },
                {
                    "_id": 0
                }
            ).sort(
                "pendingAmount",
                -1
            )

        )

        print("MEMBERS FOUND:", len(members))

        if not members:

            return {
                "question": message,
                "aiReply": (
                    f"No members found with pending amount "
                    f"greater than Rs. {amount}."
                )
            }

        lines = []

        for member in members:

            lines.append(
                f"{member.get('memberNo', member.get('id', 'N/A'))} - "
                f"{member.get('firstName', '')} "
                f"{member.get('lastName', '')} : "
                f"Rs. {member.get('pendingAmount', 0)}"
            )

        return {
            "question": message,
            "aiReply": (
                f"Found {len(members)} members with pending "
                f"amount greater than Rs. {amount}.\n\n"
                + "\n".join(lines)
            ),
            "memberResults": members
        }


    # =================================================
    # HIGHEST PENDING BALANCE
    # =================================================

    elif (
        "highest pending" in lower_message
        or "higest pending" in lower_message
        or "highest pending balance" in lower_message
        or "higest pending balance" in lower_message
        or "maximum pending" in lower_message
        or "top pending" in lower_message
        or "who has the highest pending balance" in lower_message
    ):

        print("HIGHEST PENDING BLOCK HIT")

        member = db.members.find_one(
            {
                "clubId": club_id,
                "pendingAmount": {"$gt": 0}
            },
            {
                "_id": 0
            },
            sort=[("pendingAmount", -1)]
        )

        print("HIGHEST MEMBER:", member)

        if not member:

            return {
                "question": message,
                "aiReply": "No members have pending balances."
            }

        return {
            "question": message,
            "aiReply": (
                f"{member.get('firstName', '')} "
                f"{member.get('lastName', '')} "
                f"({member.get('memberNo', member.get('id', 'N/A'))}) "
                f"has the highest pending balance of "
                f"Rs. {member.get('pendingAmount', 0)}."
            ),
            "memberResults": [member]
        }

    # =================================================
    # LOWEST PENDING BALANCE
    # =================================================

    elif (
        "lowest pending" in lower_message
        or "lowest pending balance" in lower_message
        or "low pending" in lower_message
        or "lowest pending amount" in lower_message
        or "lowest balance" in lower_message
        or "minimum pending" in lower_message
        or "who has the lowest pending balance" in lower_message
    ):

        print("LOWEST PENDING BLOCK HIT")

        member = db.members.find_one(
            {
                "clubId": club_id,
                "pendingAmount": {"$gt": 0}
            },
            {
                "_id": 0
            },
            sort=[("pendingAmount", 1)]
        )

        print("LOWEST MEMBER:", member)

        if not member:

            return {
                "question": message,
                "aiReply": "No members have pending balances."
            }

        return {
            "question": message,
            "aiReply": (
                f"{member.get('firstName', '')} "
                f"{member.get('lastName', '')} "
                f"({member.get('memberNo', member.get('id', 'N/A'))}) "
                f"has the lowest pending balance of "
                f"Rs. {member.get('pendingAmount', 0)}."
            ),
            "memberResults": [member]
        }

    # =================================================
    # LIST ALL PENDING BALANCES
    # =================================================

    elif (
        "list all the pending balance" in lower_message
        or "list all pending balance" in lower_message
        or "list pending balance" in lower_message
        or "show pending balance" in lower_message
        or "show all pending balances" in lower_message
        or "pending balances" in lower_message
        or "pending balance list" in lower_message
        or "list all pending" in lower_message
        or "pending members" in lower_message
        or "show pending members" in lower_message
    ):

        print("LIST ALL PENDING BALANCES BLOCK HIT")

        members = list(
            db.members.find(
                {
                    "clubId": club_id,
                    "pendingAmount": {
                        "$gt": 0
                    }
                },
                {
                    "_id": 0
                }
            ).sort(
                "pendingAmount",
                -1
            )
        )

        print("CLUB ID:", club_id)
        print("MEMBERS FOUND:", len(members))
        print("FIRST MEMBER:", members[0] if members else None)

        if not members:

            return {
                "question": message,
                "aiReply": "No members have pending balances."
            }

        lines = []

        for member in members:

            lines.append(
                f"{member.get('memberNo', member.get('id', 'N/A'))} - "
                f"{member.get('firstName', '')} "
                f"{member.get('lastName', '')} : "
                f"Rs. {member.get('pendingAmount', 0)}"
            )

        return {
            "question": message,
            "aiReply": (
                f"Found {len(members)} members with pending balances.\n\n"
                + "\n".join(lines)
            ),
            "memberResults": members
        }



    # =================================================
    # MEMBERS WITH OVERDUE AMC  ← moved up: must be before intent=="pending"
    # because "amc" triggers pending intent and was never reached below
    # =================================================

    elif "overdue amc" in lower_message:

        members = list(
            db.members.find(
                {
                    "clubId": club_id,
                    "amcStatus": "overdue"
                },
                {
                    "_id": 0
                }
            )
        )

        names = ", ".join(
            f"{m['firstName']} {m['lastName']}"
            for m in members
        )

        return {
            "question": message,
            "aiReply": f"Members with overdue AMC: {names}",
            "memberResults": members
        }

    # =================================================
    # MEMBER PENDING AMOUNT
    # =================================================

    elif intent == "pending":

        member = smart_find_member(
            message,
            club_id
        )

        # Multiple members found
        if isinstance(member, list):

            names = []

            for m in member:

                names.append(
                    f"{m.get('memberNo', m.get('id'))} - "
                    f"{m.get('firstName','')} "
                    f"{m.get('lastName','')}"
                )

            return {
                "question": message,
                "aiReply": (
                    "Multiple members found:\n\n"
                    + "\n".join(names)
                    + "\n\nPlease specify the member number."
                )
            }

        # Single member found
        elif member:

            return {
                "question": message,
                "aiReply": (
                    f"{member.get('firstName','')} "
                    f"{member.get('lastName','')} "
                    f"has a pending amount of "
                    f"Rs. {member.get('pendingAmount', 0)}."
                ),
                "memberResults": [member]
            }

        # No member found
        else:

            return {
                "question": message,
                "aiReply": (
                    "Member not found.\n"
                    "Try using Member ID, Member Number, "
                    "First Name or Full Name."
                )
            }



    # =================================================
    # HIGHEST RECEIVED AMOUNT  ← moved before intent==received
    # so "Highest received" / "Received highest" don't get
    # swallowed by the member-lookup received block
    # =================================================

    elif (
        "highest received" in lower_message
        or "received highest" in lower_message
        or "highest received amount" in lower_message
        or "maximum received" in lower_message
        or "top received" in lower_message
    ):

        pipeline = [
            {"$match": {"clubId": club_id}},
            {"$group": {"_id": "$memberId", "totalReceived": {"$sum": "$receivedAmount"}}},
            {"$sort": {"totalReceived": -1}},
            {"$limit": 1}
        ]

        result = list(db.transaction_histories.aggregate(pipeline))

        if result:

            member = db.members.find_one(
                {"id": result[0]["_id"]},
                {"_id": 0}
            )

            return {
                "question": message,
                "aiReply": (
                    f"{member['firstName']} {member['lastName']} "
                    f"received the highest amount of "
                    f"Rs. {result[0]['totalReceived']}."
                )
            }

        return {
            "question": message,
            "aiReply": "No transaction data found."
        }

    # =================================================
    # LOWEST RECEIVED AMOUNT  ← moved before intent==received
    # =================================================

    elif (
        "lowest received" in lower_message
        or "received lowest" in lower_message
        or "lowest received amount" in lower_message
        or "minimum received" in lower_message
    ):

        pipeline = [
            {"$match": {"clubId": club_id}},
            {"$group": {"_id": "$memberId", "totalReceived": {"$sum": "$receivedAmount"}}},
            {"$sort": {"totalReceived": 1}},
            {"$limit": 1}
        ]

        result = list(db.transaction_histories.aggregate(pipeline))

        if result:

            member = db.members.find_one(
                {"id": result[0]["_id"]},
                {"_id": 0}
            )

            return {
                "question": message,
                "aiReply": (
                    f"{member['firstName']} {member['lastName']} "
                    f"received the lowest amount of "
                    f"Rs. {result[0]['totalReceived']}."
                )
            }

        return {
            "question": message,
            "aiReply": "No transaction data found."
        }

    # =================================================
    # TOTAL RECEIVED
    # =================================================

    elif intent == "received" and (
        "mem_" in lower_message
        or "m-" in lower_message
        or "member" in lower_message
        or "received" in lower_message
        or "paid" in lower_message
        or "collection from" in lower_message
        or "by " in lower_message
        or "of " in lower_message
        or "for " in lower_message
    ):

        member_result = smart_find_member(
            message,
            club_id
        )

        # -----------------------------------------
        # Multiple members found
        # -----------------------------------------

        if isinstance(member_result, list):

            names = []

            for m in member_result:

                names.append(
                    f"{m.get('memberNo', m.get('id'))} - "
                    f"{m.get('firstName','')} "
                    f"{m.get('lastName','')}"
                )

            return {
                "question": message,
                "aiReply": (
                    "I found multiple members:\n\n"
                    + "\n".join(names)
                    + "\n\nPlease specify the member."
                )
            }

        # -----------------------------------------
        # Single member found
        # -----------------------------------------

        elif member_result:

            import re as _re

            # Optional year filter: "in 2026", "in 2025" etc.
            year_match = _re.search(r"\b(20\d{2})\b", lower_message)
            year_filter = year_match.group(1) if year_match else None

            txn_query = {
                "memberId": member_result["id"],
                "clubId": club_id
            }

            if year_filter:
                txn_query["createdDate"] = {"$regex": year_filter}

            transactions = list(
                db.transaction_histories.find(
                    txn_query,
                    {"_id": 0}
                )
            )

            total_received = sum(
                txn.get("receivedAmount", 0)
                for txn in transactions
            )

            total_pending = sum(
                txn.get("balanceAmount", 0)
                for txn in transactions
            )

            completed = len([
                t for t in transactions
                if t.get("paymentStatus", "").lower() == "completed"
            ])

            partial = len([
                t for t in transactions
                if t.get("paymentStatus", "").lower() == "partial"
            ])

            return {

                "question": message,

                "aiReply": (
                    f"{member_result['firstName']} "
                    f"{member_result['lastName']} has"
                    f"{' (in ' + year_filter + ')' if year_filter else ''}:\n\n"

                    f"Total Received : Rs. {total_received}\n"
                    f"Pending Amount : Rs. {member_result.get('pendingAmount',0)}\n"
                    f"Total Transactions : {len(transactions)}\n"
                    f"Completed Payments : {completed}\n"
                    f"Partial Payments : {partial}"
                ),

                "transactionResults": transactions

            }

        else:

            return {

                "question": message,

                "aiReply": (
                    "Member not found.\n"
                    "Try using Member ID, Member Number, "
                    "First Name or Full Name."
                )

            }

    

    
    # =================================================
    # RECENT TRANSACTIONS
    # =================================================

    elif (
        "recent transaction" in lower_message
        or "recent transactions" in lower_message
        or "show recent transaction" in lower_message
        or "show recent transactions" in lower_message
        or "latest transaction" in lower_message
        or "latest transactions" in lower_message
    ):

        transactions = list(
            db.transaction_histories.find(
                {
                    "clubId": club_id
                },
                {
                    "_id": 0
                }
            )
            .sort("createdDate", -1)
            .limit(10)
        )

        if not transactions:

            return {
                "question": message,
                "aiReply": "No transactions found."
            }

        lines = []

        for txn in transactions:

            member = db.members.find_one(
                {
                    "id": txn["memberId"]
                },
                {
                    "_id": 0
                }
            )

            member_name = (
                f"{member.get('firstName', '')} "
                f"{member.get('lastName', '')}"
                if member
                else txn["memberId"]
            )

            lines.append(
                f"{member_name} | "
                f"Invoice {txn.get('invoiceNo', '-')}, "
                f"Received Rs.{txn.get('receivedAmount', 0)}, "
                f"Balance Rs.{txn.get('balanceAmount', 0)}, "
                f"Status {txn.get('paymentStatus', '-')}"
            )

        return {
            "question": message,
            "aiReply": (
                "Latest 10 transactions:\n\n"
                + "\n".join(lines)
            ),
            "transactionResults": transactions
        }

    # =================================================
    # DATE RANGE
    # =================================================

    elif "between" in lower_message:

        import re

        dates = re.findall(

            r"\d{4}-\d{2}-\d{2}",

            lower_message

        )

        if len(dates) == 2:

            start = dates[0]

            end = dates[1]

            transactions = list(

                db.transaction_histories.find(

                    {

                        "clubId": club_id,

                        "createdDate": {

                            "$gte": start,

                            "$lte": end

                        }

                    },

                    {

                        "_id": 0

                    }

                )

            )

            return {

                "question": message,

                "aiReply":
                f"Found {len(transactions)} transactions between {start} and {end}.",

                "transactionResults": transactions

            }

    
    # =================================================
    # TRANSACTIONS AFTER MONTH
    # =================================================

    elif "after" in lower_message:

        month_map = {
            "january": "01",
            "february": "02",
            "march": "03",
            "april": "04",
            "may": "05",
            "june": "06",
            "july": "07",
            "august": "08",
            "september": "09",
            "october": "10",
            "november": "11",
            "december": "12"
        }

        month = None

        for key in month_map:
            if key in lower_message:
                month = month_map[key]
                break

        if month:

            start_date = f"2026-{month}-01"

            transactions = list(

                db.transaction_histories.find(

                    {
                        "clubId": club_id,
                        "createdDate": {
                            "$gte": start_date
                        }
                    },

                    {
                        "_id": 0
                    }

                )

            )

            return {

                "question": message,

                "aiReply":
                f"Found {len(transactions)} transactions after {start_date}.",

                "transactionResults": transactions

            }



    # =================================================
    # MONTH-NAME TRANSACTION FILTER
    # Must be BEFORE intent==transactions to avoid interception
    # e.g. "list all transactions done in April"
    # =================================================

    elif any(
        month in lower_message
        for month in [
            "january","february","march","april","may","june",
            "july","august","september","october","november","december"
        ]
    ) and any(
        kw in lower_message
        for kw in ["transaction","transactions","payment","payments","done in"]
    ) and not any(
        kw in lower_message
        for kw in ["mem_","m-","member","sneha","john","amit","rahul"]
    ):

        month_map = {
            "january":"01","february":"02","march":"03","april":"04",
            "may":"05","june":"06","july":"07","august":"08",
            "september":"09","october":"10","november":"11","december":"12"
        }

        month_num = None
        month_name = None

        for key, val in month_map.items():
            if key in lower_message:
                month_num = val
                month_name = key.capitalize()
                break

        if month_num:

            month_prefix = f"2026-{month_num}"

            transactions = list(
                db.transaction_histories.find(
                    {
                        "clubId": club_id,
                        "createdDate": {"$regex": month_prefix}
                    },
                    {"_id": 0}
                ).sort("createdDate", -1)
            )

            return {
                "question": message,
                "aiReply": (
                    f"Found {len(transactions)} transactions "
                    f"in {month_name} 2026."
                ),
                "transactionResults": transactions
            }

    # =================================================
    # TXN-ID LOOKUP
    # Must be BEFORE intent==transactions
    # e.g. "Show transaction TXN-1057"
    # =================================================

    elif "txn-" in lower_message or "txn_" in lower_message:

        import re

        match = re.search(r"txn[-_]\d+", lower_message)

        if match:

            txn_id = match.group().upper().replace("_", "-")

            txn = db.transaction_histories.find_one(
                {
                    "$or": [
                        {"transactionId": txn_id},
                        {"invoiceNo": txn_id}
                    ]
                },
                {"_id": 0}
            )

            if txn:

                return {
                    "question": message,
                    "aiReply": (
                        f"Transaction {txn_id}:\n"
                        f"Member   : {txn.get('memberId', '-')}\n"
                        f"Received : Rs. {txn.get('receivedAmount', 0)}\n"
                        f"Balance  : Rs. {txn.get('balanceAmount', 0)}\n"
                        f"Status   : {txn.get('paymentStatus', '-')}\n"
                        f"Method   : {txn.get('paymentMethod', '-')}\n"
                        f"Date     : {str(txn.get('createdDate', '-'))[:10]}"
                    ),
                    "transactionResults": [txn]
                }

            else:

                return {
                    "question": message,
                    "aiReply": f"No transaction found with ID {txn_id}."
                }

    # =================================================
    # CASH / CARD / UPI TRANSACTIONS
    # Must be BEFORE intent==transactions
    # e.g. "Show cash transactions", "Show card transactions"
    # =================================================

    elif (
        "cash transaction" in lower_message
        or "cash transactions" in lower_message
        or "card transaction" in lower_message
        or "card transactions" in lower_message
        or "upi transaction" in lower_message
        or "upi transactions" in lower_message
    ):

        if "card" in lower_message:
            payment_method = "card"
        elif "cash" in lower_message:
            payment_method = "cash"
        else:
            payment_method = "upi"

        transactions = list(
            db.transaction_histories.find(
                {
                    "clubId": club_id,
                    "paymentMethod": payment_method
                },
                {"_id": 0}
            )
        )

        return {
            "question": message,
            "aiReply": (
                f"Found {len(transactions)} "
                f"{payment_method.upper()} transactions."
            ),
            "transactionResults": transactions
        }

    # =================================================
    # GST QUERIES
    # Must be BEFORE intent==transactions
    # e.g. "Highest GST transaction", "Total GST collected"
    # =================================================

    elif "gst" in lower_message:

        if "highest" in lower_message or "maximum" in lower_message:

            txn = db.transaction_histories.find_one(
                {"clubId": club_id},
                {"_id": 0},
                sort=[("gstAmount", -1)]
            )

            if txn:

                return {
                    "question": message,
                    "aiReply": (
                        f"Highest GST transaction:\n"
                        f"Invoice  : {txn.get('invoiceNo', '-')}\n"
                        f"GST      : Rs. {txn.get('gstAmount', 0)}\n"
                        f"Received : Rs. {txn.get('receivedAmount', 0)}\n"
                        f"Member   : {txn.get('memberId', '-')}"
                    ),
                    "transactionResults": [txn]
                }

        pipeline = [
            {"$match": {"clubId": club_id}},
            {"$group": {"_id": None, "totalGST": {"$sum": "$gstAmount"}}}
        ]

        result = list(db.transaction_histories.aggregate(pipeline))
        total_gst = result[0]["totalGST"] if result else 0

        return {
            "question": message,
            "aiReply": f"Total GST collected: Rs. {total_gst}."
        }

    # =================================================
    # TOP N INVOICES BY PAYMENT AMOUNT
    # Must be BEFORE intent==transactions / received
    # e.g. "Show top 5 invoices by payment amount"
    # =================================================

    elif "top" in lower_message and "invoice" in lower_message:

        import re

        match = re.search(r"(\d+)", lower_message)
        limit = int(match.group(1)) if match else 5

        transactions = list(
            db.transaction_histories.find(
                {"clubId": club_id},
                {"_id": 0}
            ).sort("receivedAmount", -1).limit(limit)
        )

        lines = []
        for txn in transactions:
            lines.append(
                f"Invoice {txn.get('invoiceNo', '-')} | "
                f"Rs. {txn.get('receivedAmount', 0)} | "
                f"{txn.get('paymentStatus', '-')}"
            )

        return {
            "question": message,
            "aiReply": (
                f"Top {limit} invoices by payment amount:\n\n"
                + "\n".join(lines)
            ),
            "transactionResults": transactions
        }

    # =================================================
    # MEMBER TRANSACTIONS
    # =================================================

    elif intent == "transactions":

        import re

        member = find_member_from_message(
            message,
            club_id
        )

        print("MEMBER FOUND:", member)

        if member:

            count = None

            if "last" in lower_message:

                match = re.search(
                    r"last\s+(\d+)",
                    lower_message
                )

                if match:
                    count = int(match.group(1))

            elif "show" in lower_message:

                match = re.search(
                    r"show\s+(\d+)",
                    lower_message
                )

                if match:
                    count = int(match.group(1))

            query = {
                "memberId": member["id"]
            }

            if club_id:
                query["clubId"] = club_id

            print("TRANSACTION QUERY:", query)

            cursor = (
                db.transaction_histories.find(
                    query,
                    {"_id": 0}
                )
                .sort("createdDate", -1)
            )

            if count:
                cursor = cursor.limit(count)

            transactions = list(cursor)

            print("TRANSACTIONS FOUND:", len(transactions))

            if not transactions:

                return {
                    "question": message,
                    "aiReply": (
                        f"No transactions found for "
                        f"{member['firstName']} "
                        f"{member['lastName']}."
                    )
                }

            lines = []

            for txn in transactions:

                lines.append(
                    f"Invoice {txn.get('invoiceNo', '-')}, "
                    f"Received Rs.{txn.get('receivedAmount', 0)}, "
                    f"Balance Rs.{txn.get('balanceAmount', 0)}, "
                    f"Status {txn.get('paymentStatus', '-')}"
                )

            title = (
                f"Last {len(transactions)} transactions"
                if count
                else f"Found {len(transactions)} transactions"
            )

            return {
                "question": message,
                "aiReply": (
                    f"{title} for "
                    f"{member['firstName']} "
                    f"{member['lastName']}.\n\n"
                    + "\n".join(lines)
                ),
                "transactionResults": transactions
            }

        return {
            "question": message,
            "aiReply": "Member not found."
        }
     




    elif (
    "show all members" in lower_message
    or "list all members" in lower_message
    or "show members" in lower_message
    ):


        members = list(
            db.members.find(
                {
                    "clubId": club_id
                },
                {
                    "_id": 0
                }
            )
        )

        lines = []

        for member in members:

            lines.append(
                f"{member['memberNo']} - "
                f"{member['firstName']} "
                f"{member['lastName']}"
            )

        return {
            "question": message,
            "aiReply": (
                f"Found {len(members)} members.\n\n"
                + "\n".join(lines)
            ),
            "memberResults": members
        }

    # =================================================
    # PAYMENT METHOD FILTER
    # =================================================

    elif (
        "upi payment" in lower_message
        or "upi payments" in lower_message
        or "online payment" in lower_message
        or "online payments" in lower_message
        or "card payment" in lower_message
        or "card payments" in lower_message
        or "payment method" in lower_message
        or "show cash" in lower_message
        or "show upi" in lower_message
        or "show card" in lower_message
    ):

        payment_method = None

        if "upi" in lower_message:
            payment_method = "upi"

        elif "online" in lower_message:
            payment_method = "online"

        elif "card" in lower_message:
            payment_method = "card"
        
        print("PAYMENT METHOD BLOCK HIT")
        print(lower_message)
        print(payment_method)

        transactions = list(

            db.transaction_histories.find(

                {
                    "clubId": club_id,
                    "paymentMethod": payment_method
                },

                {
                    "_id": 0
                }

            )

        )

        return {

            "question": message,

            "aiReply":
            f"Found {len(transactions)} {payment_method.upper()} payment transactions.",

            "transactionResults": transactions

        }

    # =================================================
    # TODAY TRANSACTIONS
    # =================================================

    elif "today" in lower_message:

        from datetime import datetime

        today = datetime.now().strftime("%Y-%m-%d")

        transactions = list(

            db.transaction_histories.find(

                {
                    "clubId": club_id,
                    "createdDate": {
                        "$regex": today
                    }
                },

                {
                    "_id": 0
                }

            )

        )

        return {

            "question": message,

            "aiReply":
            f"Found {len(transactions)} transactions today.",

            "transactionResults": transactions

        }

    # =================================================
    # THIS MONTH
    # =================================================

    elif "this month" in lower_message:

        from datetime import datetime

        month = datetime.now().strftime("%Y-%m")

        transactions = list(

            db.transaction_histories.find(

                {
                    "clubId": club_id,
                    "createdDate": {
                        "$regex": month
                    }
                },

                {
                    "_id": 0
                }

            )

        )

        return {

            "question": message,

            "aiReply":
            f"Found {len(transactions)} transactions this month.",

            "transactionResults": transactions

        }

    # =================================================
    # DATE SEARCH
    # =================================================

    elif (
        "transactions on" in lower_message
        or "payments on" in lower_message
    ):

        import re

        match = re.search(r"\d{4}-\d{2}-\d{2}", lower_message)

        if match:

            date = match.group()

            transactions = list(

                db.transaction_histories.find(

                    {
                        "clubId": club_id,
                        "createdDate": {
                            "$regex": date
                        }
                    },

                    {
                        "_id": 0
                    }

                )

            )

            return {

                "question": message,

                "aiReply":
                f"Found {len(transactions)} transactions on {date}.",

                "transactionResults": transactions

            }

    # =================================================
    # CLUB COLLECTION
    # =================================================

    elif "club_" in lower_message:

        import re

        match = re.search(r"club_\d+", lower_message)

        if match:

            club = match.group()

            transactions = list(

                db.transaction_histories.find(

                    {

                        "clubId": club

                    },

                    {

                        "_id": 0

                    }

                )

            )

            total = sum(

                txn.get("receivedAmount", 0)

                for txn in transactions

            )

            return {

                "question": message,

                "aiReply":
                f"{club} has collected Rs. {total}.",

                "transactionResults": transactions

            }


    # =================================================
    # STAFF COLLECTION
    # =================================================

    elif (

        "staff_" in lower_message
        or "staff collection" in lower_message
        or "collection by staff" in lower_message
        or "total collection by staff" in lower_message
        or "how much did staff" in lower_message

    ):

        import re

        match = re.search(r"staff_\d+", lower_message)

        if match:

            staff = match.group()

            transactions = list(

                db.transaction_histories.find(

                    {

                        "staffId": staff

                    },

                    {

                        "_id": 0

                    }

                )

            )

            total = sum(

                txn.get("receivedAmount", 0)

                for txn in transactions

            )

            return {

                "question": message,

                "aiReply":
                f"{staff} collected Rs. {total}.",

                "transactionResults": transactions

            }

    # =================================================
    # AMC PAYMENTS
    # =================================================

    elif (

        "show amc payments" in lower_message
        or "amc transactions" in lower_message
        or "total amc received" in lower_message

    ):

        transactions = list(

            db.transaction_histories.find(

                {

                    "types": "AMC"

                },

                {

                    "_id": 0

                }

            )

        )

        total = sum(

            txn.get("receivedAmount", 0)

            for txn in transactions

        )

        return {

            "question": message,

            "aiReply":
            f"Found {len(transactions)} AMC payments. Total AMC collection is Rs. {total}.",

            "transactionResults": transactions

        }

    # =================================================
    # RECENT 10 PAYMENTS
    # =================================================

    elif "recent 10 payments" in lower_message:

        transactions = list(

            db.transaction_histories.find(

                {

                    "clubId": club_id

                },

                {

                    "_id": 0

                }

            )

            .sort("createdDate", -1)

            .limit(10)

        )

        return {

            "question": message,

            "aiReply":
            "Showing latest 10 payments.",

            "transactionResults": transactions

        }

    # =================================================
    # FIX 3a: WHAT IS AMC — standalone block (was buried)
    # =================================================

    elif (
        "what is amc" in lower_message
        or "amc payment" in lower_message
        or "amc collection" in lower_message
    ):

        return {
            "question": message,
            "aiReply":
            "AMC (Annual Membership Charge) is the yearly fee collected from members for maintaining active membership."
        }

    # =================================================
    # FIX 3b: MEMBERSHIP RENEWAL — standalone block (was buried)
    # =================================================

    elif (
        "membership renewal" in lower_message
        or "renewal process" in lower_message
    ):

        return {
            "question": message,
            "aiReply":
            "Membership renewal is completed after successful AMC payment verification."
        }

    # =================================================
    # FIX 3c: PAYMENT STATUS — standalone block (was buried)
    # =================================================

    elif "payment status" in lower_message:

        return {
            "question": message,
            "aiReply":
            "Payment Status can be Partial or Completed. Partial means balance is pending while Completed means full payment is received."
        }

    # =================================================
    # FIX 3d: BALANCE AMOUNT — standalone block (was buried)
    # =================================================

    elif "balance amount" in lower_message:

        return {
            "question": message,
            "aiReply":
            "Balance Amount is the remaining amount to be paid after deducting the received amount."
        }

    # =================================================
    # FIX 3e: INVOICE NUMBER — standalone block (was buried)
    # =================================================

    elif "invoice number" in lower_message:

        return {
            "question": message,
            "aiReply":
            "Invoice Number is a unique identifier generated for every payment transaction."
        }

    # =================================================
    # FIX 3f: SLIP NUMBER — standalone block (was buried)
    # =================================================

    elif "slip number" in lower_message:

        return {
            "question": message,
            "aiReply":
            "Slip Number is the payment receipt reference used to identify a transaction."
        }

    # =================================================
    # SMART LEDGER ADDITIONAL QUERIES
    # =================================================

    elif (

        "invoice" in lower_message
        or "slip" in lower_message
        or "cash payment" in lower_message
        or "cash transaction" in lower_message
        or "cash payments" in lower_message
        or "amc payment" in lower_message
        or "amc collection" in lower_message
        or "membership renewal" in lower_message
        or "renewal process" in lower_message
        or "payment status" in lower_message
        or "balance amount" in lower_message
        or "invoice number" in lower_message
        or "slip number" in lower_message
        or "total collection" in lower_message
        or "overall collection" in lower_message
        or "total revenue" in lower_message
        or "highest payment" in lower_message
        or "largest payment" in lower_message
        or "maximum payment" in lower_message
        or "lowest payment" in lower_message
        or "minimum payment" in lower_message
        or "smallest payment" in lower_message
        or "high pending" in lower_message
        or "pending greater than" in lower_message
        or "club_" in lower_message
        or "staff_" in lower_message
        or "today" in lower_message
        or "this month" in lower_message
        or "january" in lower_message
        or "february" in lower_message
        or "march" in lower_message
        or "april" in lower_message
        or "may" in lower_message
        or "june" in lower_message
    ):

        # ---------------- Invoice ----------------

        if "invoice" in lower_message:

            import re

            match = re.search(r"inv-\d+", lower_message)

            if match:

                invoice = match.group().upper()

                txn = db.transaction_histories.find_one(
                    {
                        "invoiceNo": invoice
                    },
                    {
                        "_id": 0
                    }
                )

                if txn:

                    ai_reply = (
                        f"Invoice : {invoice}\n"
                        f"Received Amount : Rs.{txn['receivedAmount']}\n"
                        f"Balance Amount : Rs.{txn['balanceAmount']}\n"
                        f"Payment Status : {txn['paymentStatus']}"
                    )

                    return {
                        "question": message,
                        "aiReply": ai_reply
                    }

        # ---------------- Slip ----------------

        if "slip" in lower_message:

            import re

            match = re.search(r"sl-\d+", lower_message)

            if match:

                slip = match.group().upper()

                txn = db.transaction_histories.find_one(
                    {
                        "slipNo": slip
                    },
                    {
                        "_id": 0
                    }
                )

                if txn:

                    ai_reply = (
                        f"Slip : {slip}\n"
                        f"Invoice : {txn['invoiceNo']}\n"
                        f"Received : Rs.{txn['receivedAmount']}\n"
                        f"Pending : Rs.{txn['balanceAmount']}"
                    )

                    return {
                        "question": message,
                        "aiReply": ai_reply
                    }

        # ---------------- Cash ----------------

        if "cash" in lower_message:

            transactions = list(

                db.transaction_histories.find(
                    {
                        "paymentMethod": "cash"
                    },
                    {
                        "_id": 0
                    }
                )

            )

            return {
                "question": message,
                "aiReply": f"Found {len(transactions)} cash payment transactions.",
                "transactionResults": transactions
            }

        # ---------------- Collection ----------------

        if (
            "total collection" in lower_message
            or "overall collection" in lower_message
            or "total revenue" in lower_message
        ):

            transactions = list(

                db.transaction_histories.find(
                    {},
                    {
                        "_id": 0
                    }
                )

            )

            total = sum(
                txn.get("receivedAmount", 0)
                for txn in transactions
            )

            return {
                "question": message,
                "aiReply": f"Total Collection : Rs.{total}"
            }

        # ---------------- Highest Payment ----------------

        if (
            "highest payment" in lower_message
            or "largest payment" in lower_message
            or "maximum payment" in lower_message
        ):

            txn = db.transaction_histories.find_one(
                sort=[
                    (
                        "receivedAmount",
                        -1
                    )
                ]
            )

            return {
                "question": message,
                "aiReply": (
                    f"Highest Payment : Rs.{txn['receivedAmount']}\n"
                    f"Member : {txn['memberId']}"
                )
            }

        # ---------------- Lowest Payment ----------------

        if (
            "lowest payment" in lower_message
            or "minimum payment" in lower_message
            or "smallest payment" in lower_message
        ):

            txn = db.transaction_histories.find_one(
                sort=[
                    (
                        "receivedAmount",
                        1
                    )
                ]
            )

            return {
                "question": message,
                "aiReply": (
                    f"Lowest Payment : Rs.{txn['receivedAmount']}\n"
                    f"Member : {txn['memberId']}"
                )
            }

        return {
            "question": message,
            "aiReply":
            "Smart Ledger AI Assistant supports member payments, AMC, transactions, invoices, payment slips, collections, clubs, and finance-related queries only."
        }

    

    

    



    # =================================================
    # KNOWLEDGE SEARCH
    # =================================================

    knowledge_results = search_documents(message)

    # =================================================
    # AI REPLY
    # =================================================

    ai_reply = generate_ai_reply(
        message,
        transactions if transactions else members,
        knowledge_results
    )

    # =================================================
    # SAVE CHAT HISTORY
    # =================================================

    chat_data = {

        "clubId": club_id,

        "question": message,

        "answer": ai_reply,

        "transactions": transactions,

        "members": members,

        "knowledge": knowledge_results
    }

    db.chat_histories.insert_one(chat_data)

    # =================================================
    # RESPONSE
    # =================================================

    return {

        "question": message,

        "aiReply": ai_reply,

        "transactionResults": transactions,

        "memberResults": members,

        "knowledgeResults": knowledge_results
    }


# =====================================================
# DASHBOARD STATS
# =====================================================

@router.get("/api/dashboard/stats")
def dashboard_stats(
    user=Depends(verify_token)
):

    total_members = db.members.count_documents({})

    total_transactions = (
        db.transaction_histories.count_documents({})
    )

    total_clubs = (
        db.clubs.count_documents({})
    )

    return {

        "totalMembers": total_members,

        "totalTransactions": total_transactions,

        "totalClubs": total_clubs
    }


# =====================================================
# GET CHAT HISTORY
# =====================================================

@router.get("/api/ai/chat-history")
def get_chat_history(
    user=Depends(verify_token)
):

    chats = list(
        db.chat_histories.find(
            {},
            {"_id": 0}
        ).sort("_id", -1)
    )

    return chats