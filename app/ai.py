import requests
import config
import logging
import asyncio
from typing import Optional

YOUR_STATIC_IP = "92.255.170.197"
PORT = "1234"

URL = f"http://{YOUR_STATIC_IP}:{PORT}/v1/chat/completions"

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def send_message(text: str, tokens: int = 150) -> str:
    """Отправка сообщения в LLM API и получение ответа"""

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
        "stream": False,
    }

    # Увеличиваем таймауты для долгих ответов
    # (connect_timeout, read_timeout) - read_timeout увеличен до 300 секунд (5 минут)
    connect_timeout = 30  # 30 секунд на подключение
    read_timeout = 300  # 5 минут на чтение ответа

    try:
        # Запускаем синхронный запрос в отдельном потоке, чтобы не блокировать event loop
        response = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: requests.post(
                URL,
                headers=headers,
                json=payload,
                timeout=(connect_timeout, read_timeout),
            ),
        )

        if response.status_code == 200:
            result = response.json()
            try:
                assistant_message = (
                    result.get("choices", [{}])[0]
                    .get("message", {})
                    .get("content", "")
                )
                assistant_message = assistant_message.strip()

                if not assistant_message:
                    logger.warning(
                        f"API вернул пустой ответ для текста: {text[:50]}..."
                    )
                    return "🤔 Модель не смогла сгенерировать ответ. Попробуйте переформулировать вопрос."

                return assistant_message

            except (KeyError, IndexError, AttributeError) as e:
                logger.error(
                    f"Ошибка парсинга ответа API: {e}, Response: {result}"
                )
                return "⚠️ Ошибка обработки ответа от сервера"
        else:
            logger.error(
                f"API ошибка: {response.status_code} - {response.text[:200]}"
            )
            return f"🔌 Сервер вернул ошибку {response.status_code}. Попробуйте позже."

    except requests.exceptions.ConnectTimeout:
        logger.error(f"Таймаут подключения к API ({connect_timeout} сек)")
        return f"⏰ Не удалось подключиться к серверу за {connect_timeout} секунд. Попробуйте позже."

    except requests.exceptions.ReadTimeout:
        logger.error(f"Таймаут чтения ответа от API ({read_timeout} сек)")
        return f"⏰ Сервер слишком долго генерирует ответ (больше {read_timeout//60} минут). Попробуйте сократить запрос."

    except requests.exceptions.Timeout:
        logger.error("Общий таймаут подключения к API")
        return "⏰ Сервер не отвечает. Попробуйте позже."

    except requests.exceptions.ConnectionError:
        logger.error(f"Ошибка подключения к {URL}")
        return "🌐 Не удалось подключиться к серверу. Проверьте соединение."

    except Exception as e:
        logger.error(f"Неожиданная ошибка: {e}")
        return "💥 Произошла непредвиденная ошибка. Попробуйте снова."
