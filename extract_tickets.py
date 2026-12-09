import os
from openai import OpenAI
from dotenv import load_dotenv
from ticket_model import TicketInfo

load_dotenv()
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL", "https://openrouter.ai/api/v1")
)

# Five free-text customer tickets
tickets = [
    "Hi, I am Rahul. My iPhone 16 is overheating frequently.",

    "My name is Priya. I paid twice for my subscription. Please help me get a refund.",

    "This is Arjun. I cannot log in to my account after resetting my password.",

    "I am Sneha. My Samsung TV screen keeps flickering. I need help urgently.",

    "Hello, I am Kiran. I want to update my email address in my account."
]

def extract_ticket(text):
    response = client.chat.completions.create(
        model="meta/muse-ember-1.1:free",
         messages=[
            {
                "role": "system",
                "content": """
                You are a customer support ticket information extractor.

                Extract the following fields:
                customer_name, product, issue_type, urgency, summary.

                Rules:
                - Return all five fields.
                - customer_name and product must be strings.
                - Use Unknown if the name or product is missing.
                - issue_type must be a string.
                - urgency must be an integer from 1 to 5.
                - summary must be a short string.
                - Do not invent customer information.
                - Return only valid JSON.
                """
            },
            {
                "role": "user",
                "content": f"Extract ticket information from:\n{text}"
            }
        ],
        response_format={"type": "json_object"},
        temperature=0
    )
    # Get JSON response from LLM
    json_text = response.choices[0].message.content

    # Validate JSON using Pydantic
    ticket = TicketInfo.model_validate_json(json_text)

    return ticket

# Process all five tickets
for index, text in enumerate(tickets, start=1):

    print(f"\nTicket {index}")
    print("-" * 40)

    try:
        result = extract_ticket(text)

        print(result.model_dump_json(indent=2))

    except Exception as e:
        print("Error:", e)