import os
import re
import requests
from datetime import datetime

def fetch_latest_releases(username, token):
    headers = {"Authorization": f"Bearer {token}"}
    query = """
    query {
      user(login: "%s") {
        repositories(first: 100, privacy: PUBLIC, orderBy: {field: PUSHED_AT, direction: DESC}) {
          nodes {
            name
            releases(first: 1, orderBy: {field: CREATED_AT, direction: DESC}) {
              nodes {
                name
                publishedAt
                url
              }
            }
          }
        }
      }
    }
    """ % username
    
    response = requests.post("https://api.github.com/graphql", json={"query": query}, headers=headers)
    if response.status_code != 200:
        print("Failed to fetch data:", response.text)
        return []
    
    data = response.json()
    repos = data.get("data", {}).get("user", {}).get("repositories", {}).get("nodes", [])
    
    releases = []
    for repo in repos:
        repo_name = repo["name"]
        repo_releases = repo.get("releases", {}).get("nodes", [])
        if repo_releases:
            release = repo_releases[0]
            releases.append({
                "repo": repo_name,
                "name": release["name"] or "Release",
                "publishedAt": release["publishedAt"],
                "url": release["url"]
            })
            
    # Sort by publishedAt descending
    releases.sort(key=lambda x: x["publishedAt"], reverse=True)
    return releases[:5]

def main():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        print("Missing GITHUB_TOKEN environment variable.")
        return
        
    releases = fetch_latest_releases("iad1tya", token)
    
    release_md = ""
    for r in releases:
        try:
            date_obj = datetime.strptime(r["publishedAt"], "%Y-%m-%dT%H:%M:%SZ")
            date_str = date_obj.strftime("%B %d, %Y")
        except:
            date_str = r["publishedAt"].split("T")[0]
            
        release_md += f"* **[{r['repo']}]({r['url']})**: {r['name']} - {date_str}\n"
        
    if not releases:
        release_md = "*No recent releases found.*\n"
        
    with open("README.md", "r", encoding="utf-8") as f:
        readme = f.read()
        
    # Replace the block
    pattern = re.compile(r"<!-- releases starts -->.*<!-- releases ends -->", re.DOTALL)
    new_readme = pattern.sub(f"<!-- releases starts -->\n{release_md}\n<!-- releases ends -->", readme)
    
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(new_readme)
        print("README updated successfully.")

if __name__ == "__main__":
    main()
