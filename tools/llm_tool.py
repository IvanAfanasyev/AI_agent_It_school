import os
from dotenv import load_dotenv
from gigachat import GigaChat

load_dotenv()

credentials = os.environ.get("GIGACHAT_CREDENTIALS")

if not credentials:
    raise ValueError("Не найден GIGACHAT_CREDENTIALS в .env файле")


client = GigaChat(
    credentials=credentials,
    verify_ssl_certs=False
)


def classify_user_query(user_query: str) -> str:
    prompt = f"""
Определи тип пользовательского запроса.

Запрос:
{user_query}

Возможные типы:
weather — пользователь спрашивает про погоду, температуру, дождь, ветер, влажность, осадки.
github — пользователь спрашивает про GitHub-репозиторий или даёт ссылку github.com или формат owner/repo.
news — пользователь просит новости, дайджест, свежую информацию, обсуждения или материалы по теме.
unknown — если запрос не подходит ни под один тип.

Верни только одно слово:
weather
github
news
unknown
"""

    response = client.chat(prompt)

    query_type = response.choices[0].message.content.strip().lower()

    allowed_types = {"weather", "github", "news", "unknown"}

    if query_type not in allowed_types:
        return "unknown"

    return query_type


def generate_weather_answer(user_query: str, weather_data: dict) -> str:
    prompt = f"""
Ты AI-агент, который отвечает на вопросы пользователя о погоде.

Вопрос пользователя:
{user_query}

Данные из погодного API:
{weather_data}

Главное правило:
Отвечай ТОЛЬКО на те погодные параметры, которые явно спросил пользователь.

Параметры:
- температура: temperature_2m
- ощущается как: apparent_temperature
- влажность: relative_humidity_2m
- ветер: wind_speed_10m
- осадки: precipitation, rain, showers, snowfall

Правила:
- Если пользователь спросил только температуру, укажи только температуру.
- Если пользователь спросил температуру и влажность, укажи только температуру и влажность.
- Если пользователь спросил дождь или осадки, ответь только про осадки.
- Если пользователь спросил ветер, ответь только про ветер.
- Полную сводку давай только если пользователь спросил "погода", "какая погода", "что с погодой" или похожий общий запрос.
- Не добавляй влажность, ветер, осадки и "ощущается как", если пользователь их не просил.
- Не выдумывай данные.
- Не перечисляй JSON.
- Отвечай коротко на русском языке.
"""

    response = client.chat(prompt)

    return response.choices[0].message.content.strip()


def generate_github_answer(user_query: str, repo_data: dict) -> str:
    prompt = f"""
Ты AI-агент, который помогает понять GitHub-репозиторий.

Вопрос пользователя:
{user_query}

Данные из GitHub API:
{repo_data}

Правила:
- Отвечай обычным текстом для терминала.
- Не используй Markdown.
- Не используй символы ##, **, `.
- Не используй Markdown-ссылки.
- Пиши живым русским языком.
- Не делай сухую таблицу характеристик.
- Не выдумывай факты.
- Если README отсутствует или не даёт информации, прямо скажи об этом.
- Если анализ ограничен только README и файлами в корне, честно укажи это.

Что нужно обязательно раскрыть:
- название репозитория;
- ссылка на репозиторий;
- какая ветка анализировалась;
- что это за проект и для чего он нужен;
- что удалось понять из README;
- какие файлы и папки видны в корне проекта;
- основной язык программирования;
- звёзды, форки, открытые issues;
- дата последнего обновления;
- кому этот проект может быть полезен.

Стиль ответа:
- 3–5 коротких абзацев;
- без канцелярита;
- без чрезмерной похвалы;
- если проект маленький или учебный, скажи это нейтрально.
"""

    response = client.chat(prompt)
    answer = response.choices[0].message.content.strip()

    return answer


def generate_digest_answer(user_query: str, digest_data: dict) -> str:
    prompt = f"""
Ты AI-агент, который делает краткий дайджест по материалам Hacker News.

Вопрос пользователя:
{user_query}

Данные из Hacker News API:
{digest_data}

Правила:
- Отвечай на русском языке.
- Пиши обычным текстом для терминала.
- Не используй Markdown.
- Не выдумывай материалы.
- Используй только данные из articles.
- В начале укажи, что источник данных — Hacker News.
- Укажи поисковую тему из поля query.
- Выбери 3–5 наиболее полезных материалов.
- Для каждого материала укажи название, дату публикации, кратко о чём он и ссылку, если она есть.
- Если материалы выглядят старыми или не очень релевантными, честно скажи об этом.
- В конце дай короткий вывод по найденным материалам.
"""

    response = client.chat(prompt)
    answer = response.choices[0].message.content.strip()

    return answer