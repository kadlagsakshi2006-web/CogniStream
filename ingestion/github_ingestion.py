import json
import urllib.request
import os

GITHUB_USERNAME = "kadlagsakshi2006-web"

def fetch_github_activity(username):
    url = f"https://api.github.com/users/{username}/events/public"

    try:
        request = urllib.request.Request(
            url,
            headers={"User-Agent": "CogniStream"}
        )

        with urllib.request.urlopen(request) as response:
            data = json.loads(response.read().decode())

        os.makedirs("data/raw", exist_ok=True)

        with open("data/raw/github_activity.json", "w") as file:
            json.dump(data, file, indent=4)

        print("GitHub activity fetched successfully!")
        print("Total events:", len(data))

    except Exception as e:
        print("Error:", e)


if __name__ == "__main__":
    fetch_github_activity(GITHUB_USERNAME)