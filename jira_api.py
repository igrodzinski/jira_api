import requests
from requests.auth import HTTPBasicAuth
import json

# ==============================
# KONFIGURACJA
# ==============================
EMAIL = "twoj_email@example.com"
API_TOKEN = "TWÓJ_API_TOKEN"
DOMAIN = "twoja-domena.atlassian.net"

auth = HTTPBasicAuth(EMAIL, API_TOKEN)
headers = {"Accept": "application/json", "Content-Type": "application/json"}


# ==============================
# 1. Pobranie danych z konkretnego zgłoszenia
# ==============================
def get_issue(issue_key: str):
    url = f"https://{DOMAIN}/rest/api/2/issue/{issue_key}"
    response = requests.get(url, headers=headers, auth=auth)
    if response.status_code == 200:
        return response.json()
    else:
        raise Exception(f"Błąd {response.status_code}: {response.text}")


# ==============================
# 2. Pobranie danych o użytkowniku
# ==============================
def get_user(account_id: str):
    url = f"https://{DOMAIN}/rest/api/2/user?accountId={account_id}"
    response = requests.get(url, headers=headers, auth=auth)
    if response.status_code == 200:
        return response.json()
    else:
        raise Exception(f"Błąd {response.status_code}: {response.text}")


# ==============================
# 3. Wyszukiwanie zgłoszeń wg JQL
# ==============================
def search_issues(jql: str, max_results: int = 10):
    url = f"https://{DOMAIN}/rest/api/2/search"
    query = {
        "jql": jql,
        "startAt": 0,
        "maxResults": max_results,
        "fields": ["key", "summary", "status", "assignee"]
    }
    response = requests.post(url, headers=headers, auth=auth, json=query)
    if response.status_code == 200:
        return response.json().get("issues", [])
    else:
        raise Exception(f"Błąd {response.status_code}: {response.text}")


# ==============================
# 4. Utworzenie podzadania
# ==============================
def create_subtask(parent_key: str, project_key: str, summary: str, description: str):
    url = f"https://{DOMAIN}/rest/api/2/issue"
    payload = {
        "fields": {
            "project": {"key": project_key},
            "parent": {"key": parent_key},
            "summary": summary,
            "description": description,
            "issuetype": {"name": "Sub-task"}
        }
    }
    response = requests.post(url, headers=headers, auth=auth, json=payload)
    if response.status_code in (200, 201):
        return response.json()
    else:
        raise Exception(f"Błąd {response.status_code}: {response.text}")


# ==============================
# 5. Dodanie komentarza do zgłoszenia
# ==============================
def add_comment(issue_key: str, comment_body: str):
    url = f"https://{DOMAIN}/rest/api/2/issue/{issue_key}/comment"
    payload = {"body": comment_body}
    response = requests.post(url, headers=headers, auth=auth, json=payload)
    if response.status_code in (200, 201):
        return response.json()
    else:
        raise Exception(f"Błąd {response.status_code}: {response.text}")


# ==============================
# 6. Utworzenie normalnego zgłoszenia (issue)
# ==============================
def create_issue(project_key: str, issuetype: str, summary: str, description: str, assignee_account_id: str = None):
    """
    project_key          – klucz projektu (np. TEST)
    issuetype            – typ zgłoszenia (np. "Task", "Bug", "Story")
    summary              – tytuł zgłoszenia
    description          – opis zgłoszenia
    assignee_account_id  – opcjonalnie: accountId użytkownika, któremu przypisujemy
    """
    url = f"https://{DOMAIN}/rest/api/2/issue"
    fields = {
        "project": {"key": project_key},
        "summary": summary,
        "description": description,
        "issuetype": {"name": issuetype}
    }
    if assignee_account_id:
        fields["assignee"] = {"accountId": assignee_account_id}

    payload = {"fields": fields}

    response = requests.post(url, headers=headers, auth=auth, json=payload)
    if response.status_code in (200, 201):
        return response.json()
    else:
        raise Exception(f"Błąd {response.status_code}: {response.text}")


# ==============================
# PRZYKŁADOWE UŻYCIE
# ==============================
if __name__ == "__main__":
    # 6. Tworzenie normalnego zgłoszenia
    new_issue = create_issue(
        project_key="TEST",
        issuetype="Task",  # może być "Bug", "Story", "Incident" itd.
        summary="Nowe zgłoszenie testowe",
        description="Opis zgłoszenia testowego utworzonego przez API",
        assignee_account_id="12345:abcd-efgh-6789"  # możesz pominąć jeśli ma być nieprzypisane
    )
    print("Utworzono zgłoszenie:", new_issue["key"])
