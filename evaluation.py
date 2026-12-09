
import os
import json
from pathlib import Path
from openai import OpenAI
from dotenv import load_dotenv

# Load API key from .env
load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL", "https://openrouter.ai/api/v1")
)

BASE_DIR = Path(__file__).resolve().parent


# Load prompt based on version
def load_prompt(version):

    file_path = BASE_DIR / "prompts" / f"classifier_{version}.txt"

    with open(file_path, "r", encoding="utf-8") as file:
        return file.read()


# Evaluate classifier
def run_eval(version):

    # Load selected prompt
    prompt_template = load_prompt(version)

    # Read golden dataset
    with open(BASE_DIR / "golden.jsonl", "r", encoding="utf-8") as file:
        golden_data = [
            json.loads(line)
            for line in file
            if line.strip()
        ]

    correct = 0
    total = len(golden_data)

    print(f"\nEvaluating Classifier {version}")
    print("-" * 40)

    for item in golden_data:

        ticket = item["ticket"]
        expected = item["category"]

        # Insert ticket into prompt
        prompt = prompt_template.replace("{ticket}", ticket)

        try:
            response = client.chat.completions.create(
                model="meta/muse-ember-1.1:free",
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=0
            )

            predicted = response.choices[0].message.content.strip()

            # Compare prediction with expected output
            if predicted.lower() == expected.lower():
                correct += 1
                result = "PASS"
            else:
                result = "FAIL"

            print(f"Ticket: {ticket}")
            print(f"Expected: {expected}")
            print(f"Predicted: {predicted}")
            print(f"Result: {result}")
            print("-" * 40)

        except Exception as e:
            print(f"Error: {e}")
            print("Result: FAIL")
            print("-" * 40)

    # Calculate accuracy
    accuracy = (correct / total) * 100 if total else 0

    print("\nEvaluation Summary")
    print("=" * 40)
    print(f"Total Tickets: {total}")
    print(f"Correct Predictions: {correct}")
    print(f"Wrong Predictions: {total - correct}")
    print(f"Accuracy: {accuracy:.2f}%")

    print(f"Accuracy: {accuracy:.2f}%")

    return accuracy


# Run evaluation
if __name__ == "__main__":

    run_eval("v1")
    run_eval("v2")
if __name__ == "__main__":

    v1_accuracy = run_eval("v1")

    v2_accuracy = run_eval("v2")

    difference = v2_accuracy - v1_accuracy

    print("\nV1 vs V2 Comparison")
    print("=" * 40)

    print(f"V1 Accuracy: {v1_accuracy:.2f}%")
    print(f"V2 Accuracy: {v2_accuracy:.2f}%")

    print(f"Accuracy Difference: {difference:+.2f}%")