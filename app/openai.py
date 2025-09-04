from openai import OpenAI, OpenAIError
import os
from dotenv import load_dotenv
load_dotenv()


client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def extract_keywords(prompt: str) -> list[str]:
    system_prompt = (
        "Sen bir yemek arama asistanısın. "
        "Görev: Kullanıcının yazdığı metinden sadece yemek için anlamlı anahtar kelimeleri çıkar. "
        "Gereksiz kelimeleri dahil etme."
    )
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ]
        )
        text = response.choices[0].message.content
        keywords = [w.strip() for w in text.split(",") if w.strip()]
        return keywords
    except OpenAIError as e:
        print("⚠️ OpenAI hatası:", e)
        return prompt.lower().split()
