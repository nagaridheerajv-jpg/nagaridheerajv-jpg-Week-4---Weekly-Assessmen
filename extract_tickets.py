import os
import json

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import ValidationError

from ticket_model import TicketInfo


load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL", "https://openrouter.ai/api/v1"),
)

tickets = [
    "Hi, I am Rahul. My iPhone 16 is overheating frequently.",
    "My name is Priya. I paid twice for my subscription. Please help me get a refund.",
    "This is Arjun. I cannot log in to my account after resetting my password.",
    "I am Sneha. My Samsung TV screen keeps flickering. I need help urgently.",
    "Hello, I am Kiran. I want to update my email address in my account.",
]


def extract_ticket(text):
    messages = [
        {
            "role": "system",
            "content": """
            You are a customer support ticket information extractor.

            Extract these fields:
            customer_name, product, issue_type, urgency, summary.

            Rules:
            - Return all five fields.
            - customer_name and product must be strings.
            - Use Unknown if name or product is missing.
            - issue_type must be a string.
            - urgency must be an integer between 1 and 5.
            - summary must be a short string.
            - Do not invent customer information.
            - Return only valid JSON.
            """,
        },
        {
            "role": "user",
            "content": f"Extract ticket information from:\n{text}",
        },
    ]

    for attempt in range(1, 4):
        try:
            response = client.chat.completions.create(
                model="meta/muse-ember-1.1:free",
                messages=messages,
                response_format={"type": "json_object"},
                temperature=0,
            )

            json_text = response.choices[0].message.content
            return TicketInfo.model_validate_json(json_text)

        except ValidationError as error:
            if attempt == 3:
                break

            messages.append({"role": "assistant", "content": json_text})
            messages.append(
                {
                    "role": "user",
                    "content": (
                        "Your previous JSON failed Pydantic validation.\n"
                        f"Validation error:\n{error}\n"
                        "Correct the JSON and return only the corrected JSON object."
                    ),
                }
            )

        except Exception as error:
            if attempt == 3:
                break

            messages.append(
                {
                    "role": "user",
                    "content": (
                        f"The previous extraction attempt failed: {error}\n"
                        "Please try again and return only the corrected JSON object."
                    ),
                }
            )

    return {
        "success": False,
        "attempts": 3,
        "error": "Ticket extraction failed after 3 attempts",
    }


def main():
    for index, text in enumerate(tickets, start=1):
        print(f"\nTicket {index}")
        print("-" * 40)

        try:
            result = extract_ticket(text)
            if isinstance(result, TicketInfo):
                print(result.model_dump_json(indent=2))
            else:
                print(json.dumps(result, indent=2))
        except Exception as error:
            print("Error:", error)


if __name__ == "__main__":
    main()
