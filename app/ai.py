import httpx
import config
import logging
import json

YOUR_STATIC_IP = "92.255.170.197"
PORT = "1234"

URL = f"http://{YOUR_STATIC_IP}:{PORT}/v1/chat/completions"

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def send_message(text: str, tokens: int = 150) -> str:
    """Отправка сообщения в LLM API и получение ответа через stream"""

    # Проверка на пустое сообщение
    if not text or not text.strip():
        return "❌ Сообщение не может быть пустым"

    headers = {
        "Authorization": f"Bearer {config.settings.TOKEN}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": "qwen3.6-35b-a3b-uncensored-hauhaucs-aggressive",
        "messages": [
            {"role": "system", "content": "Ты плохиш!!!"},
            {"role": "user", "content": text},
        ],
        "temperature": 0.7,
        "max_tokens": tokens,
        "stream": True,  # Включаем стриминг
    }

    # Бесконечный таймаут
    timeout = httpx.Timeout(connect=30.0, read=None, write=None, pool=None)

    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            full_response = ""

            async with client.stream(
                "POST", URL, headers=headers, json=payload
            ) as response:
                if response.status_code != 200:
                    error_text = await response.aread()
                    logger.error(
                        f"API ошибка: {response.status_code} - {error_text[:200]}"
                    )
                    return f"🔌 Сервер вернул ошибку {response.status_code}"

                # Читаем стрим
                async for line in response.aiter_lines():
                    if not line:
                        continue

                    # Убираем "data: " в начале
                    if line.startswith("data: "):
                        data = line[6:]

                        # Проверяем конец стрима
                        if data == "[DONE]":
                            break

                        try:
                            chunk = json.loads(data)
                            # Извлекаем текст из чанка
                            content = (
                                chunk.get("choices", [{}])[0]
                                .get("delta", {})
                                .get("content", "")
                            )
                            if content:
                                full_response += content
                        except json.JSONDecodeError as e:
                            logger.warning(
                                f"Ошибка парсинга JSON: {e}, строка: {data[:100]}"
                            )
                            continue

            # Проверяем, что получили не пустой ответ
            full_response = full_response.strip()
            if not full_response:
                logger.warning(
                    f"API вернул пустой ответ для текста: {text[:50]}..."
                )
                return "🤔 Модель не смогла сгенерировать ответ. Попробуйте переформулировать вопрос."

            return full_response

    except httpx.ConnectTimeout:
        logger.error("Таймаут подключения к API (30 сек)")
        return "⏰ Не удалось подключиться к серверу за 30 секунд. Проверьте соединение."

    except httpx.ConnectError as e:
        logger.error(f"Ошибка подключения к {URL}: {e}")
        return f"🌐 Не удалось подключиться к серверу {YOUR_STATIC_IP}:{PORT}. Проверьте, запущен ли сервер."

    except httpx.RemoteProtocolError as e:
        logger.error(f"Сервер разорвал соединение: {e}")
        return "🔌 Сервер разорвал соединение. Попробуйте еще раз или уменьшите длину запроса."

    except Exception as e:
        logger.error(f"Неожиданная ошибка: {e}", exc_info=True)
        return "💥 Произошла непредвиденная ошибка. Попробуйте снова."
