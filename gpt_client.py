# gpt_client.py
import os
import time
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def ask_gpt(system_prompt, conversation, retries=2):
    """
    system_prompt: str, personality + puzzle prompt
    conversation: list of {"role": "...", "content": "..."}
    retries: number of attempts if API call fails
    """
    messages = [{"role": "system", "content": system_prompt}] + conversation

    for attempt in range(retries):
        try:
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=messages,
                temperature=0.3,
                top_p=0.8,
                frequency_penalty=0.5
            )
            return response.choices[0].message.content

        except Exception as e:
            if attempt < retries - 1:
                time.sleep(1)
            else:
                raise e
