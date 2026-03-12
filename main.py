import os
import sys
from dotenv import load_dotenv
from github import Github
from openai import OpenAI

# Lade Umgebungsvariablen aus der .env Datei
load_dotenv()

# Initialisierung der Clients
openai_api_key = os.getenv("OPENAI_API_KEY")
github_token = os.getenv("GITHUB_TOKEN")

if not openai_api_key:
    print("Fehler: OPENAI_API_KEY fehlt in der .env Datei.")
    sys.exit(1)

client = OpenAI(api_key=openai_api_key)
g = Github(github_token) if github_token else Github()

def get_repo_info(repo_name):
    """Holt grundlegende Informationen über ein GitHub-Repository."""
    try:
        repo = g.get_repo(repo_name)
        readme = repo.get_readme().decoded_content.decode('utf-8')
        # Wir nehmen nur die ersten 2000 Zeichen des READMEs, um Token-Limits zu sparen
        return {
            "name": repo.full_name,
            "description": repo.description,
            "stars": repo.stargazers_count,
            "readme": readme[:2000]
        }
    except Exception as e:
        return {"error": str(e)}

def ask_ai_about_repo(repo_info, question):
    """Nutzt OpenAI, um Fragen über das Repository zu beantworten."""
    system_prompt = (
        "Du bist ein hilfreicher KI-Assistent, der GitHub-Repositories analysiert. "
        "Hier sind Informationen über ein Repository:\n"
        f"Name: {repo_info['name']}\n"
        f"Beschreibung: {repo_info['description']}\n"
        f"README-Auszug: {repo_info['readme']}\n"
    )
    
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": question}
            ]
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Fehler bei der OpenAI-Anfrage: {str(e)}"

def main():
    print("--- GitHub AI Repository Analyzer ---")
    repo_name = input("Gib den Namen des GitHub-Repositories ein (z.B. 'openai/openai-python'): ")
    
    print(f"\nHole Informationen für {repo_name}...")
    repo_info = get_repo_info(repo_name)
    
    if "error" in repo_info:
        print(f"Fehler beim Abrufen des Repositories: {repo_info['error']}")
        return

    print(f"Repository gefunden: {repo_info['name']}")
    
    while True:
        question = input("\nWas möchtest du über dieses Repository wissen? (oder 'exit' zum Beenden): ")
        if question.lower() == 'exit':
            break
        
        print("\nKI denkt nach...")
        answer = ask_ai_about_repo(repo_info, question)
        print(f"\nAntwort:\n{answer}")

if __name__ == "__main__":
    main()
