import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/114.0.0.0 Safari/537.36"
    )
}

def search_recipes(keywords: list[str]):
    query = "+".join(keywords)
    url = f"https://www.nefisyemektarifleri.com/?s={query}"

    response = requests.get(url, headers=HEADERS, timeout=10)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    results = []
    seen_links = set()

    for item in soup.select(".recipe-cards [data-jshref]"):
        raw_link = item.get("data-jshref")
        if not raw_link:
            continue

        link = raw_link.split("#")[0]

        if link not in seen_links:
            seen_links.add(link)

            img_el = item.select_one("img.wp-post-image")
            image_url = None
            if img_el:
                image_url = (
                    img_el.get("data-src")
                    or img_el.get("data-lazy-src")
                    or img_el.get("src")
                )

            results.append({
                "title": link.split("/")[-2].replace("-", " ").title(),
                "link": link,
                "image": image_url or "https://via.placeholder.com/400x300"
            })

        if len(results) >= 5:
            break

    return results


def get_recipe_details(url: str):
    response = requests.get(url, headers=HEADERS, timeout=10)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    title_el = soup.select_one("h1")
    title = title_el.get_text(strip=True) if title_el else None

    img_el = soup.select_one(".recipe-image img")
    image = None
    if img_el:
        image = (
            img_el.get("data-src")
            or img_el.get("data-lazy-src")
            or img_el.get("src")
        )
    if not image or image.endswith(".gif"):
        image = "https://via.placeholder.com/400x300"

    ingredients_sections = []
    seen_groups = set()

    for section in soup.select("div.recipe-materials-div"):
        p_tags = section.select("p")
        ul_tags = section.select("ul.recipe-materials")

        if p_tags:  
            for p_tag in p_tags:
                text = p_tag.get_text(strip=True)

                if not text or "http" in text.lower():
                    continue

                group_title = text
                ul_tag = p_tag.find_next_sibling("ul", class_="recipe-materials")

                if ul_tag:
                    items = [li.get_text(strip=True) for li in ul_tag.select("li")]
                    if items and (group_title, tuple(items)) not in seen_groups:
                        ingredients_sections.append({
                            "group": group_title,
                            "items": items
                        })
                        seen_groups.add((group_title, tuple(items)))
        else: 
            for ul_tag in ul_tags:
                items = [li.get_text(strip=True) for li in ul_tag.select("li")]
                if items and ("Genel", tuple(items)) not in seen_groups:
                    ingredients_sections.append({
                        "group": "Genel",
                        "items": items
                    })
                    seen_groups.add(("Genel", tuple(items)))

    steps = [li.get_text(strip=True) for li in soup.select("ol.recipe-instructions li")]

    return {
        "title": title,
        "link": url,
        "image": image,
        "ingredients": ingredients_sections,
        "steps": steps
    }
