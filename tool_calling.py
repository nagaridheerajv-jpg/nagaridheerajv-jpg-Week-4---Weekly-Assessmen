
import os
import json

from openai import OpenAI
from dotenv import load_dotenv

from tools.customer_tool import get_customer
from tools.order_tool import get_order_status, create_database

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL", "https://openrouter.ai/api/v1")

)


# Tool definitions for the LLM
tools = [

    {
        "type": "function",
        "function": {
            "name": "get_customer",
            "description": "Retrieve customer details using customer ID",
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "string",
                        "description": "Customer ID"
                    }
                },
                "required": ["customer_id"],
                "additionalProperties": False
            },
            "strict": True
        }
    },

    {
        "type": "function",
        "function": {
            "name": "get_order_status",
            "description": "Retrieve order details and status using order ID",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "Order ID"
                    }
                },
                "required": ["order_id"],
                "additionalProperties": False
            },
            "strict": True
        }
    }

]


# Available Python functions
available_functions = {
    "get_customer": get_customer,
    "get_order_status": get_order_status
}


# Execute selected tool safely
def execute_tool(tool_name, arguments):

    if tool_name not in available_functions:
        return {
            "success": False,
            "data": None,
            "error": f"Unknown tool: {tool_name}"
        }

    try:
        if not isinstance(arguments, dict):
            raise ValueError("Tool arguments must be a JSON object")

        expected_keys = {
            "get_customer": {"customer_id"},
            "get_order_status": {"order_id"}
        }

        if set(arguments.keys()) != expected_keys[tool_name]:
            raise ValueError("Invalid tool parameters")

        result = available_functions[tool_name](**arguments)

        # Return clean structured result
        return result

    except Exception as e:
        return {
            "success": False,
            "data": None,
            "error": str(e)
        }


# Chat function with automatic tool selection
def chat(user_question):

    messages = [
        {
            "role": "system",
            "content": """
            You are a software company support assistant.

            You can use these tools:
            1. get_customer(customer_id)
            2. get_order_status(order_id)

            Rules:
            - Decide when a tool is necessary.
            - Use the correct tool and parameters.
            - Never invent customer or order details.
            - Use tool results to answer the user.
            - If a tool returns an error, clearly explain it.
            - If information is not available, say so.
            """
        },
        {
            "role": "user",
            "content": user_question
        }
    ]

    # Allow multiple rounds of tool calls
    for _ in range(5):

        response = client.chat.completions.create(
            model="meta/muse-ember-1.1:free",
            messages=messages,
            tools=tools,
            tool_choice="auto",
            temperature=0
        )

        assistant_message = response.choices[0].message

        # No tool required: return final answer
        if not assistant_message.tool_calls:

            return assistant_message.content

        # Add assistant tool-call message
        messages.append(
            assistant_message.model_dump(exclude_none=True)
        )

        # Execute every requested tool call
        for tool_call in assistant_message.tool_calls:

            tool_name = tool_call.function.name

            try:
                arguments = json.loads(
                    tool_call.function.arguments
                )

                print(f"Calling tool: {tool_name}")
                print(f"Arguments: {arguments}")

                result = execute_tool(
                    tool_name,
                    arguments
                )

            except (json.JSONDecodeError, ValueError) as e:
                result = {
                    "success": False,
                    "data": None,
                    "error": str(e)
                }

            print("Tool result:", result)

            # Send structured result back to LLM
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result)
            })

    return "Unable to complete the request within the tool-call limit."


# Run application
if __name__ == "__main__":

    create_database()

    question = input("Ask your question: ")

    answer = chat(question)

    print("\nAssistant:", answer)
