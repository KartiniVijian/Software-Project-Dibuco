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

session = Blueprint('session', __name__)

@session.route('/session', methods=['GET'])
def index():

    def parse_articles(file_name, parse_file_name):
        with open(file_name, 'r') as file:
            messages = json.load(file)

        parsed_articles = []
        seen_articles = set()  # Set to track unique (title, url) pairs

        for msg in messages:
            # Split message lines and remove empty lines
            lines = [line.strip() for line in msg['message'].split('\n') if line.strip()]
            
            article_index = 0

            # Loop through the titles and bodies in pairs
            for i in range(1, len(lines), 2):
                title = lines[i]
                body = lines[i + 1] if i + 1 < len(lines) else ""

                # Check if there is a URL for this article
                if article_index < len(msg['urls']):
                    url = msg['urls'][article_index]
                    unique_key = (title, url)  # Unique key for each article

                    # Only add the article if it's unique
                    if unique_key not in seen_articles:
                        article = {
                            "id": msg['id'],
                            "date": msg['date'],
                            "title": title,
                            "body": body,
                            "url": url,
                        }

                        # Fetch more info from NYT API
                        # more_info = get_article_info(url)
                        # if more_info:
                        #     article["more-info"] = more_info

                        parsed_articles.append(article)
                        seen_articles.add(unique_key)  # Mark this article as seen

                    # Increment article_index only when we successfully create a unique article
                    article_index += 1

        # Save the parsed articles to a new JSON file
        with open(parse_file_name, 'w') as file:
            json.dump(parsed_articles, file, indent=2)
        print("Articles parsed and saved to", parse_file_name)


    async def fetch_messages(client, channel_username, file_name):
        try:
            channel = await client.get_entity(channel_username)
            history = await client.get_messages(channel, limit=2)

            messages = []

            for message in history:
                if message.message:
                    urls = []

                    if message.entities:
                        for entity in message.entities:
                            if isinstance(entity, MessageEntityTextUrl):
                                urls.append(entity.url)

                    messages.append({
                        "id": message.id,
                        "date": message.date.isoformat(),
                        "message": message.message,
                        "sender_id": message.from_id.user_id if message.from_id else None,
                        "urls": urls
                    })

            with open(file_name, 'w') as file:
                json.dump(messages, file, indent=2)
            print("Messages fetched and saved to output.json file.")

        except Exception as error:
            print("Error fetching messages:", error)


    # Load environment variables
    load_dotenv()

    # Load API credentials from environment variables
    api_id = os.environ.get("TELEGRAM_API_ID")
    api_hash = os.environ.get("TELEGRAM_API_HASH")

    # Channel username
    channel_username = "@nytimes"

    # Output file names
    file_name = "app/telegramAndNyt/out/output.json"
    parse_file_name = "app/telegramAndNyt/out/parsed_articles.json"

    async def startfetching():
        # Ensure output directory exists
        os.makedirs("app/telegramAndNyt/out", exist_ok=True)

        # Read session string from file or initialize a new one
        session_path = "session.txt"
        session_string = open(session_path).read(
        ) if os.path.exists(session_path) else ""
        string_session = StringSession(session_string)
        client = TelegramClient(string_session, api_id, api_hash)

        try:
            if not session_string:
                await client.start(
                    phone=lambda: input("Please enter your number: "),
                    password=lambda: getpass("Please enter your password: "),
                    code_callback=lambda: input(
                        "Please enter the code you received: "),
                )
                print("You are now connected!")
                print("Your session string:", client.session.save())

                # Save session string to a file for future use
                with open(session_path, "w") as session_file:
                    session_file.write(client.session.save())
            else:
                await client.connect()

            # Fetch and parse messages
            await fetch_messages(client, channel_username, file_name)
            parse_articles(file_name, parse_file_name)

        except Exception as error:
            if "TIMEOUT" in str(error):
                print("Connection timed out. Retrying...")
            else:
                print("An error occurred:", error)
        finally:
            await client.disconnect()

    asyncio.run(startfetching())

    return jsonify({"message":"This is session mgmt"})