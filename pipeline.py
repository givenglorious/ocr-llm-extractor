from groq import Groq
from schemas import FoodShop
import json
import os
from dotenv import load_dotenv

load_dotenv()
MODEL = "openai/gpt-oss-20b"

class GroqClient:
    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY is not set.")
        self.client = Groq(api_key=api_key)

def extract_food_shop(text: str) -> FoodShop:
    client = GroqClient().client
    response = client.chat.completions.create(
        model=MODEL,
        max_completion_tokens=2048,
        tools=[
            {
                "type": "function",
                "function": {
                    "name": "extract_food_shop_data",
                    "description": "Extracts food shop data from a receipt",
                    "parameters": FoodShop.model_json_schema()
                }
            }
        ],
        tool_choice={"type": "function",
                     "function": {"name": "extract_food_shop_data"}
                     },
        messages=[
            {"role": "system",
             "content": "Extract receipt data using the exact tool schema keys. Each item in daftar_menu MUST have exactly: name (str), price (int unit price), quantity (int), kategori (str, e.g. Food, Beverage, Electronics, Stationery, Others). Use tanggal in YYYY-MM-DD format."
            },
            {"role": "user",
             "content": f"Extract data from this receipt:\n\n{text}"
            }
        ]
    )
    tool_calls = response.choices[0].message.tool_calls
    if not tool_calls:
        raise ValueError("LLM did not return a tool call for receipt extraction.")
    args_dict = json.loads(tool_calls[0].function.arguments)
    return FoodShop(**args_dict)


if __name__ == "__main__":
    

    sample_text = """
    Warung Maju
    Telp: 08123456789
    Tanggal: 01/06/2019 12:22
    
    Ayam Geprek     2x   50.000    100.000
    Nasi Goreng     1x   30.000     30.000
    Nasi Goreng Spesial  1x  190.000  190.000
    """
    
    result = extract_food_shop(sample_text)
    print(result)