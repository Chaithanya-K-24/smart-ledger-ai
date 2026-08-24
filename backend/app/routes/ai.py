from fastapi import APIRouter
from pydantic import BaseModel
from groq import Groq

from app.config import GROQ_API_KEY
from app.database import db

from app.rag.retriever import build_context
from app.rag.prompt import SYSTEM_PROMPT

from app.startup import initialize_vector_database

router = APIRouter()

# ===========================================================
# GROQ CLIENT
# ===========================================================

client = Groq(
    api_key=GROQ_API_KEY
)

# ===========================================================
# REQUEST MODELS
# ===========================================================

class ChatRequest(BaseModel):

    clubId: str

    message: str


class SummaryRequest(BaseModel):

    clubId: str

    memberId: str


# ===========================================================
# CONVERSATION MEMORY
# ===========================================================

conversation_history = {}


def get_history(club_id):

    if club_id not in conversation_history:

        conversation_history[club_id] = []

    return conversation_history[club_id]


def save_history(club_id, question, answer):

    history = get_history(club_id)

    history.append({

        "role": "user",

        "content": question

    })

    history.append({

        "role": "assistant",

        "content": answer

    })

    if len(history) > 10:

        conversation_history[club_id] = history[-10:]


# ===========================================================
# DOMAIN CHECK USING VECTOR SEARCH
# ===========================================================

def is_ledger_question(question):

    context = build_context(question)

    if context.strip() == "":

        return False

    return True


# ===========================================================
# OUTSIDE DOMAIN REPLY
# ===========================================================

OUTSIDE_REPLY = """
I'm Smart Ledger AI Assistant.

I can assist only with:

• Members

• Transactions

• Payments

• Clubs

• AMC

• Finance

• Pending Amount

• Balance Amount

• Invoice Details

• Slip Details

• Smart Ledger Policies

Please ask a Smart Ledger related question.
"""


# ===========================================================
# CREATE PROMPT
# ===========================================================

def create_prompt(question):

    context = build_context(question)

    prompt = SYSTEM_PROMPT.format(

        context=context,

        question=question

    )

    return prompt


# ===========================================================
# GENERATE AI RESPONSE
# ===========================================================

def generate_ai(question, club_id):

    try:

        prompt = create_prompt(question)

        history = get_history(club_id)

        messages = [

            {

                "role": "system",

                "content": prompt

            }

        ]

        messages.extend(history)

        messages.append(

            {

                "role": "user",

                "content": question

            }

        )

        response = client.chat.completions.create(

            model="llama-3.3-70b-versatile",

            messages=messages,

            temperature=0.1,

            max_tokens=800

        )

        answer = response.choices[0].message.content.strip()

        save_history(

            club_id,

            question,

            answer

        )

        return answer

    except Exception as error:

        print("--------------------------------")

        print("GROQ ERROR")

        print(error)

        print("--------------------------------")

        return "Unable to generate Smart Ledger response."

# ===========================================================
# SMART LEDGER CHAT API
# ===========================================================

@router.post("/api/ai/transaction-chat")
def smart_ledger_chat(request: ChatRequest):

    try:

        question = request.message.strip()

        if question == "":

            return {

                "success": False,

                "aiReply": "Please enter a question."

            }

        # --------------------------------------
        # Check whether question belongs to
        # Smart Ledger domain
        # --------------------------------------

        if not is_ledger_question(question):

            return {

                "success": True,

                "clubId": request.clubId,

                "question": question,

                "aiReply": OUTSIDE_REPLY

            }

        # --------------------------------------
        # Generate AI Response
        # --------------------------------------

        ai_answer = generate_ai(

            question,

            request.clubId

        )

        return {

            "success": True,

            "clubId": request.clubId,

            "question": question,

            "aiReply": ai_answer

        }

    except Exception as error:

        print("--------------------------------")

        print("CHAT API ERROR")

        print(error)

        print("--------------------------------")

        return {

            "success": False,

            "aiReply": "Unable to process your request."

        }


# ===========================================================
# MEMBER SUMMARY API
# ===========================================================

@router.post("/api/ai/transaction-summary")
def transaction_summary(request: SummaryRequest):

    member = db.members.find_one(

        {

            "$or": [

                {

                    "id": request.memberId

                },

                {

                    "memberId": request.memberId

                }

            ]

        },

        {

            "_id": 0

        }

    )

    if member is None:

        return {

            "success": False,

            "message": "Member not found"

        }

    transactions = list(

        db.transaction_histories.find(

            {

                "memberId": member.get("id")

            },

            {

                "_id": 0

            }

        )

    )

    total_received = sum(

        t.get(

            "receivedAmount",

            0

        )

        for t in transactions

    )

    total_balance = sum(

        t.get(

            "balanceAmount",

            0

        )

        for t in transactions

    )

    transaction_count = len(

        transactions

    )

    last_payment = "N/A"

    if transaction_count > 0:

        latest = max(

            transactions,

            key=lambda x:

            x.get(

                "amountTakenDate",

                ""

            )

        )

        last_payment = latest.get(

            "amountTakenDate",

            "N/A"

        )

        if last_payment != "N/A":

            last_payment = last_payment.split("T")[0]

    summary = (

        f"{member.get('firstName')} "

        f"made {transaction_count} transactions. "

        f"Total receipt is ₹{total_received}. "

        f"Current outstanding balance is ₹{total_balance}. "

        f"Last payment was recorded on "

        f"{last_payment}."

    )

    return {

        "success": True,

        "memberName":

            member.get(

                "firstName",

                ""

            ),

        "stats": {

            "totalReceived":

                total_received,

            "latestBalance":

                total_balance,

            "transactionCount":

                transaction_count,

            "lastPaymentDate":

                last_payment

        },

        "summary":

            summary

    }


# ===========================================================
# AI STATUS
# ===========================================================

@router.get("/api/ai/status")
def ai_status():

    return {

        "status": "running",

        "service": "Smart Ledger AI",

        "llm": "Groq Llama 3.3",

        "rag": True,

        "vectorSearch": True

    }


# ===========================================================
# RELOAD VECTOR DATABASE
# ===========================================================

@router.post("/api/ai/reload-vector-db")
def reload_vector_database():

    try:

        initialize_vector_database()

        return {

            "success": True,

            "message":

                "Vector Database Reloaded Successfully"

        }

    except Exception as error:

        return {

            "success": False,

            "message": str(error)

        }