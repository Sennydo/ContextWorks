from dotenv import load_dotenv
import os
from google import genai
from google.genai import types

load_dotenv()

model = "gemini-3.1-flash-lite-preview"
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
placeholder = "I AM NOT GROUNDING THIS QUESTION."

class GoogleCall:
    def __init__(self, model="gemini-3.1-flash-lite-preview"):
        self.model = model
        self.client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        self.placeholder = "I AM NOT GROUNDING THIS QUESTION."

    def google_call(self, prompt, context=""):
        contents = [
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(
                        text=f"Context: {context}",
                    ),
                    types.Part.from_text(
                        text=f"Question: {prompt}",
                    ),
                ]
            )
        ]

        config = types.GenerateContentConfig(
            system_instruction="You answer using only the information provided in the context. If the relevant answer is not present, you say 'I AM NOT GROUNDING THIS QUESTION.' and then give your best response"
        )
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=contents,
                config=config
            )
            return response
        except Exception as e:
            print(f"Error: {e}")
            return None

    def decode_response(self, response):
        if not response:
            return None

        text = response.text
        complete_text = {}
        for part in response.candidates[0].content.parts:
            for i, part in enumerate(parts):
                fields = part.to_dict()
                complete_text[i] = fields

        return (text, complete_text)

    def print_response(self, response):
        if not response:
            return
        return response.text



def google_call(prompt, context=""):
    google_call = GoogleCall()
    response = google_call.google_call(prompt, context)
    return google_call.print_response(response)

def mainCall():
    response = google_call("Holla back at me", "");
    if not response:
        print("No response from Google")
        return
    print(response.text)
    print("--------------------------------\n\n")

if __name__ == "__main__":
    mainCall()