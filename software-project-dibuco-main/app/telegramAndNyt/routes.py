from flask import Blueprint, render_template, jsonify
import os
import asyncio
import json
from telethon import TelegramClient
from telethon.sessions import StringSession
from getpass import getpass
from dotenv import load_dotenv
import json
import requests
from telethon.tl.types import MessageEntityTextUrl
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
#from fetch_metadata import fetch_specific_article
from bs4 import BeautifulSoup

telegramNyt = Blueprint('telegramNyt', __name__)

@telegramNyt.route('/get', methods=['GET'])
def index():

    def fetch_specific_article(api_key: str, article_url: str):
        #"""
        #Fetch a specific NYT article using its URL.

        #:param api_key: Your NYT API key
        #:param article_url: The exact URL of the article
        #:return: The article data, or None if not found
        #"""
        clean_url = article_url.replace("?smid=tel-nytimes","")

        base_url = "https://api.nytimes.com/svc/search/v2/articlesearch.json"

        # Prepare the filter query for the web_url field
        fq = f'web_url:("{clean_url}")'

        # Request parameters
        params = {
            "fq": fq,
            "api-key": api_key
        }

        # Make the API call
        response = requests.get(base_url, params=params)

        if response.status_code == 200:
            data = response.json()
            articles = data.get("response", {}).get("docs", [])
            if articles:
                # Return the first (and likely only) matching article
                first_article = articles[0]
                first_article.pop("multimedia", None)
                # Process the "headline" field to keep only "main"
                # if "headline" in first_article and "main" in first_article["headline"]:
                #     first_article["headline"] = first_article["headline"]["main"]
                # else:
                #     first_article.pop("headline", None)  # Remove if "main" is not found
                # first_article.pop("snippet",None)
                # first_article.pop("lead_paragraph",None)
                # first_article.pop("print_section",None)
                # first_article.pop("print_page",None)
                # first_article.pop("source",None)

                metadata = {
                    "url": first_article.get("web_url"),
                    "title": first_article.get("headline", {}).get("main"),  # Use "main" from headline
                    "date": first_article.get("pub_date"),
                    "authors": [
                        {
                            "firstname": person.get("firstname"),
                            "lastname": person.get("lastname"),
                            "role": person.get("role"),
                            "organization": person.get("organization"),
                            "rank": person.get("rank")
                        }
                        for person in first_article.get("byline", {}).get("person", [])
                    ],
                    # "geolocation": first_article.get("geo_facet", []),
                    "keywords": first_article.get("keywords", []),
                    "section": first_article.get("section_name"),
                    "subsection": first_article.get("subsection_name"),
                    "doc_type": first_article.get("document_type"),
                    "type_of_material": first_article.get("type_of_material"),
                    "word_count": first_article.get("word_count"),
                }
                return metadata
            else:
                print("No article found for the given URL.")
                return None
        else:
            print(f"API call failed with status code {response.status_code}: {response.text}")
            return None


    # Example usage
    if __name__ == "__main__":
        API_KEY = os.environ.get("NY_TIMES")
        ARTICLE_URL = "https://www.nytimes.com/2024/11/22/world/middleeast/israel-hezbollah-ceasefire-lebanon.html"
    #https://www.nytimes.com/2024/11/15/world/europe/scholz-putin-russia-germany-call.html
    

        article = fetch_specific_article(API_KEY, ARTICLE_URL)

        if article:
            # Save the article to a JSON file
            output_file = "specific_article.json"
            with open(output_file, "w", encoding="utf-8") as file:
                json.dump(article, file, ensure_ascii=False, indent=4)
            print(f"Article saved to {output_file}")
        else:
            print("Failed to fetch the article.")

    
    # Path to your WebDriver
    service = Service(ChromeDriverManager().install())

    # Headless browser
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    # Load URLs from the JSON file
    with open('app/telegramAndNyt/out/parsed_articles.json', 'r') as file:
        urls = json.load(file)

    # Initialize the WebDriver
    driver = webdriver.Chrome(service=service, options=options)

    # Initialize a list to store the results
    articles = []

    for entry in urls:
        url = entry.get("url")
        if not url:
            continue  # Skip if no URL is present

        driver.get(url)

        # Get the rendered HTML
        html = driver.page_source

        # Parse with BeautifulSoup
        soup = BeautifulSoup(html, 'html.parser')
        title_tag = soup.find('h1')

        if title_tag:
            title = title_tag.get_text()
        else:
            title = "Title not found"

        paragraphs = soup.find_all('p')
        paragraphs_string = "\n".join([p.get_text() for p in paragraphs])

        
        # Cookie-related text to remove
        cookie_start = "We and our vendors use cookies"
        cookie_end ="Supported by"

        # for article in paragraphs_string:  # Iterate through each article
        if cookie_start in paragraphs_string and cookie_end in paragraphs_string:
                # Remove the cookie text from the "body"
                paragraphs_string = paragraphs_string.split(cookie_end, 1)[-1].strip()

        
        API_KEY = os.environ.get("NY_TIMES")
        metadata = fetch_specific_article(API_KEY,url)
        if metadata:
            print(f"Article saved")

        # Store the article data
        articles.append({
            "url": url,
            "title": title,
            "body": paragraphs_string,
            "metadata": metadata
        })

    # Close the WebDriver
    driver.quit()

    
    # Save all articles to a JSON file
    with open('nyt_articles.json', 'w', encoding='utf-8') as output_file:
        json.dump(articles, output_file, ensure_ascii=False, indent=4)
    print(f"Scraped {len(articles)} articles and saved to nyt_articles.json.")


    with open('nyt_articles.json', 'r', encoding='utf-8') as output_file:
        data=json.load(output_file)

    return jsonify(data)