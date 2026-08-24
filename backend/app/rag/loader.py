from app.database import db


# ==========================================================
# BUILD MEMBER DOCUMENT
# ==========================================================

def member_document(member):

    return f"""
DOCUMENT TYPE : MEMBER

Name : {member.get("firstName", "")} {member.get("lastName", "")}

Member ID : {member.get("memberId", "")}

Internal ID : {member.get("id", "")}

Email : {member.get("email", "")}

Phone : {member.get("phone", "")}

AMC Status : {member.get("amcStatus", "")}

Pending Amount : {member.get("pendingAmount", 0)}

Club ID : {member.get("clubId", "")}

Staff ID : {member.get("staffId", "")}
"""


# ==========================================================
# BUILD TRANSACTION DOCUMENT
# ==========================================================

def transaction_document(transaction):

    return f"""
DOCUMENT TYPE : TRANSACTION

Transaction ID : {transaction.get("id", "")}

Member ID : {transaction.get("memberId", "")}

Club ID : {transaction.get("clubId", "")}

Staff ID : {transaction.get("staffId", "")}

Invoice Number : {transaction.get("invoiceNo", "")}

Slip Number : {transaction.get("slipNo", "")}

Payment Status : {transaction.get("paymentStatus", "")}

Payment Method : {transaction.get("paymentMethod", "")}

Transaction Type : {transaction.get("types", "")}

Status : {transaction.get("status", "")}

Received Amount : {transaction.get("receivedAmount", 0)}

Balance Amount : {transaction.get("balanceAmount", 0)}

Pending Amount : {transaction.get("pendingAmount", 0)}

Remarks : {transaction.get("remarks", "")}

Created Date : {transaction.get("createdDate", "")}

Amount Taken Date : {transaction.get("amountTakenDate", "")}
"""


# ==========================================================
# BUILD KNOWLEDGE DOCUMENT
# ==========================================================

def knowledge_document(document):

    return f"""
DOCUMENT TYPE : KNOWLEDGE

Title : {document.get("title", "")}

Category : {document.get("category", "")}

Content :

{document.get("content", "")}

Club ID : {document.get("clubId", "")}
"""


# ==========================================================
# BUILD CLUB DOCUMENT
# ==========================================================

def club_document(club):

    return f"""
DOCUMENT TYPE : CLUB

Club Name : {club.get("clubName", "")}

Club ID : {club.get("clubId", "")}

Description : {club.get("description", "")}

Location : {club.get("location", "")}

Status : {club.get("status", "")}
"""


# ==========================================================
# LOAD EVERYTHING FROM DATABASE
# ==========================================================

def load_all_documents():

    documents = []

    # --------------------------------------
    # MEMBERS
    # --------------------------------------

    members = list(

        db.members.find({}, {"_id": 0})

    )

    for member in members:

        documents.append({

            "id": member.get("id"),

            "type": "member",

            "content": member_document(member)

        })

    # --------------------------------------
    # TRANSACTIONS
    # --------------------------------------

    transactions = list(

        db.transaction_histories.find({}, {"_id": 0})

    )

    for transaction in transactions:

        documents.append({

            "id": transaction.get("id"),

            "type": "transaction",

            "content": transaction_document(transaction)

        })

    # --------------------------------------
    # KNOWLEDGE DOCUMENTS
    # --------------------------------------

    knowledge = list(

        db.knowledge_documents.find({}, {"_id": 0})

    )

    for document in knowledge:

        documents.append({

            "id": document.get("id"),

            "type": "knowledge",

            "content": knowledge_document(document)

        })

    # --------------------------------------
    # CLUBS
    # --------------------------------------

    try:

        clubs = list(

            db.clubs.find({}, {"_id": 0})

        )

        for club in clubs:

            documents.append({

                "id": club.get("clubId"),

                "type": "club",

                "content": club_document(club)

            })

    except Exception:

        pass

    print("====================================")

    print("SMART LEDGER DOCUMENTS LOADED")

    print("Total Documents :", len(documents))

    print("====================================")

    return documents