from groq import Groq
import os
from dotenv import load_dotenv

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


def generate_ai_reply(
    question,
    transactions,
    knowledge
):

    prompt = f"""
    User Question:
    {question}

    Transactions:
    {transactions}

    Knowledge:
    {knowledge}

    Give a helpful financial assistant response.
    """

    chat_completion = client.chat.completions.create(

        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],

        model="llama-3.3-70b-versatile"
    )

    return (
        chat_completion
        .choices[0]
        .message
        .content
    )