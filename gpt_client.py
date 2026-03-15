from openai import OpenAI
import os
from dotenv import load_dotenv
import time

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# gpt_client.py
from openai import OpenAI
import os
from dotenv import load_dotenv
import time

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def ask_gpt(system_prompt, conversation, retries=2):
    """
    system_prompt: str, personality + puzzle prompt
    conversation: list of previous messages
    retries: number of attempts if API call fails
    """
    for i in range(retries):
        try:
            messages = [{"role": "system", "content": system_prompt}] + conversation
            response = client.chat.completions.create(
                model="gpt-4o",  
                messages=messages,
                temperature=0.4,
                top_p=0.9,
                frequency_penalty=0.5
            )
            return response.choices[0].message.content
        except Exception as e:
            if i < retries - 1:
                time.sleep(1)  # wait 1 second before retrying
            else:
                raise e