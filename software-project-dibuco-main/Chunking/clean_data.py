import json

def clean_articles() :
    # Load the JSON file
    with open('nyt_articles.json', 'r') as file:
        data = json.load(file)  # Load JSON as a Python object

    # Cookie-related text to remove
    cookie_start = "We and our vendors use cookies"
    cookie_end = "Supported by"

    # Process and filter the data
    if isinstance(data, list):  # Ensure data is a list
        for article in data:  # Iterate through each article
            if isinstance(article, dict) and "body" in article:  # Ensure valid dictionary
                body = article.get("body", "")  # Safely get the body

                if cookie_start in body and cookie_end in body:
                    # Remove the cookie text from the "body"
                    article["body"] = body.split(cookie_end, 1)[-1].strip()

    # Print the filtered data
    print(json.dumps(data, indent=2))  # Pretty-print the JSON data

    # Save the cleaned data to a new JSON file
    file_name = "filtered_data.json"
    with open(file_name, 'w') as file:
        json.dump(data, file, indent=2)  # Save as JSON with formatting

    print(f"\nData saved to {file_name}")