from dotenv import load_dotenv
import os
from google import genai

load_dotenv()

model = "gemini-3.1-flash-lite-preview"
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def google_call(prompt):
    response = client.models.generate_content(
        model=model,
        contents=prompt
    )
    return response.text

if __name__ == "__main__":
    print(google_call("Tell me about the history of the internet."))