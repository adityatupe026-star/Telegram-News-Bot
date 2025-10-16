import requests
import urllib.parse


BASE_URL = "https://gnews.io/api/v4/"
API_KEY = "d3c2f85bfb4d237ea6cf042d19e0ad7f"
def get_news(q=None, topic=None, max_results=5):
    """
    Fetch news from GNews API.
    Returns a list of dictionaries with title, description, url, image.
    q: search query (free text)
    topic: predefined topic
    max_results: number of articles to return
    """
    params = {
        "token": API_KEY,
        "max": max_results
    }

    if topic:
        params["topic"] = topic
    elif q:
        params["q"] = q

    # Encode parameters
    query_string = "&".join(f"{k}={urllib.parse.quote(str(v))}" for k, v in params.items())
    url = f"{BASE_URL}search?{query_string}" if q else f"{BASE_URL}top-headlines?{query_string}"

    try:
        response = requests.get(url)
        data = response.json()
        articles = data.get("articles", [])

        news_list = []
        for article in articles:
            news_list.append({
                "title": article.get("title", "No title"),
                "description": article.get("description", ""),
                "url": article.get("url", ""),
                "image": article.get("image", "")
            })

        return news_list

    except Exception as e:
        print("Error fetching news:", e)
        return [{"title": "Error fetching news", "description": str(e), "url": "", "image": ""}]
