import requests
import config

YOUR_STATIC_IP = "92.255.170.197"
PORT = "1234"

URL = f"http://{YOUR_STATIC_IP}:{PORT}/v1/chat/completions"


async def send_message(text: str) -> str:
    headers = {
        "Authorization": f"Bearer {config.settings.TOKEN}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "qwen3.6-35b-a3b-uncensored-hauhaucs-aggressive",
        "messages": [
            {"role": "system", "content": "Ты плохиш!!!"},
            {"role": "user", "content": text}
        ],
        "temperature": 0.7,
        "max_tokens": 18000,
        "stream": False
    }

    response = requests.post(URL, headers=headers, json=payload)

    if response.status_code == 200:
        result = response.json()
        assistant_message = result['choices'][0]['message']['content']
        return assistant_message
    else:
        return "Соси хуй, я залагал!"
