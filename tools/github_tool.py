import base64
import re
import requests


def extract_repo_from_query(user_query: str) -> dict:
    """
    Извлекает GitHub-репозиторий из запроса.

    Поддерживает:
    - openai/gym
    - github openai/gym
    - https://github.com/openai/gym
    - https://github.com/openai/gym/tree/some-branch
    """

    github_url_match = re.search(
        r"github\.com/([\w\-]+)/([\w\-.]+)(?:/tree/([^\s?#]+))?",
        user_query
    )

    if github_url_match:
        owner = github_url_match.group(1)
        repo = github_url_match.group(2)
        branch = github_url_match.group(3)

        return {
            "repo": f"{owner}/{repo}",
            "branch": branch,
        }

    repo_match = re.search(r"\b([\w\-]+)/([\w\-.]+)\b", user_query)

    if repo_match:
        owner = repo_match.group(1)
        repo = repo_match.group(2)

        return {
            "repo": f"{owner}/{repo}",
            "branch": None,
        }

    raise ValueError("Не удалось найти GitHub-репозиторий в запросе")


def get_repo_info(repo: str) -> dict:
    url = f"https://api.github.com/repos/{repo}"

    response = requests.get(url, timeout=20)

    if response.status_code != 200:
        raise ValueError("Репозиторий не найден")

    data = response.json()

    return {
        "full_name": data.get("full_name"),
        "name": data.get("name"),
        "owner": data.get("owner", {}).get("login"),
        "description": data.get("description"),
        "stars": data.get("stargazers_count"),
        "forks": data.get("forks_count"),
        "watchers": data.get("watchers_count"),
        "open_issues": data.get("open_issues_count"),
        "language": data.get("language"),
        "license": data.get("license", {}).get("name") if data.get("license") else None,
        "created_at": data.get("created_at"),
        "updated_at": data.get("updated_at"),
        "homepage": data.get("homepage"),
        "topics": data.get("topics", []),
        "default_branch": data.get("default_branch"),
        "url": data.get("html_url"),
    }


def get_readme(repo: str, branch: str) -> str | None:
    url = f"https://api.github.com/repos/{repo}/readme"

    response = requests.get(url, params={"ref": branch}, timeout=20)

    if response.status_code != 200:
        return None

    data = response.json()

    if data.get("encoding") != "base64":
        return None

    content = data.get("content")

    if not content:
        return None

    decoded = base64.b64decode(content).decode("utf-8", errors="replace")

    max_chars = 5000

    if len(decoded) > max_chars:
        decoded = decoded[:max_chars] + "\n...[README truncated]"

    return decoded


def get_root_files(repo: str, branch: str) -> list:
    url = f"https://api.github.com/repos/{repo}/contents"

    response = requests.get(url, params={"ref": branch}, timeout=20)

    if response.status_code != 200:
        return []

    data = response.json()

    files = []

    for item in data:
        files.append({
            "name": item.get("name"),
            "path": item.get("path"),
            "type": item.get("type"),
        })

    return files


def get_repo_data(repo: str, branch: str | None = None) -> dict:
    repo_info = get_repo_info(repo)

    target_branch = branch or repo_info["default_branch"]

    readme = get_readme(repo, target_branch)

    root_files = get_root_files(repo, target_branch)

    return {
        "repo_info": repo_info,
        "branch": target_branch,
        "readme": readme,
        "root_files": root_files,
    }