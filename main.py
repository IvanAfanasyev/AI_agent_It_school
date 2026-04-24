from tools.weather_tool import get_current_weather, extract_city_from_query
from tools.github_tool import get_repo_data, extract_repo_from_query
from tools.hn_tool import search_hacker_news, extract_news_topic
from tools.llm_tool import (
    client,
    classify_user_query,
    generate_weather_answer,
    generate_github_answer,
    generate_digest_answer,
)
from utils.save_json import save_json


def main():
    user_query = input("Введите запрос: ")

    try:
        query_type = classify_user_query(user_query)

        if query_type == "weather":
            city = extract_city_from_query(user_query, client)

            weather_data = get_current_weather(city)

            save_json(weather_data, f"data/weather_{city}.json")

            answer = generate_weather_answer(user_query, weather_data)

        elif query_type == "github":
            repo_info = extract_repo_from_query(user_query)

            repo = repo_info["repo"]
            branch = repo_info["branch"]

            repo_data = get_repo_data(repo, branch)

            save_json(repo_data, f"data/github_{repo.replace('/', '_')}.json")

            answer = generate_github_answer(user_query, repo_data)

        elif query_type == "news":
            topic = extract_news_topic(user_query, client)

            digest_data = search_hacker_news(topic)

            save_json(digest_data, f"data/digest_{topic.replace(' ', '_')}.json")

            answer = generate_digest_answer(user_query, digest_data)

        else:
            answer = (
                "Я не понял запрос. Я умею:\n"
                "- рассказывать про погоду\n"
                "- анализировать GitHub-репозитории\n"
                "- делать новостной дайджест"
            )

        print("\nОтвет:\n")
        print(answer)

    except ValueError as error:
        print("\nОшибка:")
        print(error)

    except Exception as error:
        print("\nНеожиданная ошибка:")
        print(type(error).__name__)
        print(error)


if __name__ == "__main__":
    main()