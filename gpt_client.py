# gpt_client.py
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])


def ask_gpt(system_prompt, conversation_history):
    """
    Sends a message list to GPT with the system prompt injected
    as the highest-priority message.
    
    conversation_history must be a list of:
    {"role": "user" or "assistant", "content": "..."}
    """

    # Build the full message list
    messages = [{"role": "system", "content": system_prompt}] + conversation_history

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            temperature=0.7,
            max_tokens=500
        )

        return response.choices[0].message.content

    except Exception as e:
        print("GPT ERROR:", e)
        raise

