import requests


def extract_news_topic(user_query: str, llm_client) -> str:
    prompt = f"""
Извлеки тему для поиска новостей или обсуждений.

Запрос пользователя:
{user_query}

Правила:
- Верни только тему на английском языке.
- Не добавляй пояснения.
- Не добавляй кавычки.
- Не ставь точку в конце.
- Если тему определить невозможно, верни UNKNOWN.

Примеры:
новости про искусственный интеллект -> artificial intelligence
дайджест по машинному обучению -> machine learning
что обсуждают про open source llm -> open source llm
свежие материалы про python -> python
"""

    response = llm_client.chat(prompt)

    topic = response.choices[0].message.content.strip()

    if not topic or topic.upper() == "UNKNOWN":
        raise ValueError("Не удалось определить тему для новостей")

    return topic


def search_hacker_news(query: str, limit: int = 5) -> dict:
    url = "https://hn.algolia.com/api/v1/search"

    params = {
        "query": query,
        "tags": "story",
        "hitsPerPage": limit,
    }

    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()

    data = response.json()

    articles = []

    for item in data.get("hits", []):
        articles.append({
            "title": item.get("title"),
            "url": item.get("url"),
            "author": item.get("author"),
            "points": item.get("points"),
            "comments": item.get("num_comments"),
            "created_at": item.get("created_at"),
        })

    return {
        "query": query,
        "source": "Hacker News Algolia API",
        "articles": articles,
    }