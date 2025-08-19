import json
from typing import List, Dict
from langchain.text_splitter import RecursiveCharacterTextSplitter

from Chunking.removePonctuation import remove_punctuation


def chunk_text(text: str, chunk_size: int, chunk_overlap: int) -> List[str]:
    """
    Splits the input text into chunks with specified size and overlap.

    :param text: The text to be split.
    :param chunk_size: Maximum size of each chunk.
    :param chunk_overlap: The overlap between consecutive chunks.
    :return: A list of chunks.
    """
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )
    documents = text_splitter.create_documents([text])
    return [doc.page_content for doc in documents]

def process_articles(articles: List[Dict], chunk_length: int = 3000, chunk_overlap: int = 150) -> List[Dict]:
    """
    Processes articles to split their 'body' into chunks while maintaining flat metadata.

    :param articles: The list of article dictionaries.
    :param chunk_length: Maximum allowed length per chunk, including metadata.
    :param chunk_overlap: Overlap between consecutive chunks.
    :return: A list of dictionaries with chunked articles.
    """
    processed_articles = []

    for article in articles:
        # Extract body and metadata
        body = article.get("body", "")
        body_cleaned = remove_punctuation(body)

        metadata = article.get("metadata", {})  # Assume metadata is pre-flattened

        # Calculate effective chunk size
        metadata_length = len(json.dumps(metadata))  # Approximate length of metadata as a JSON string
        effective_chunk_size = chunk_length - metadata_length

        print(f"Effective chunk size is {effective_chunk_size}")
        # Split the body into chunks
        chunks = chunk_text(body_cleaned, effective_chunk_size, chunk_overlap)

        # Add each chunk with updated metadata
        for i, chunk in enumerate(chunks):
            chunk_metadata = metadata.copy()
            chunk_metadata["chunk_id"] = str(i + 1)
            processed_articles.append({
                "chunk": chunk,
                "metadata": chunk_metadata
            })

    return processed_articles



def chunk_articles(path_to_articles: str, output_path: str = 'nyt_articles_chunked.json'):
    """
    Read articles from a JSON file, process them into chunks, and write to a new file.

    :param path_to_articles: Path to the input JSON file containing articles.
    :param output_path: Path to save the chunked articles (default 'nyt_articles_chunked.json').
    """
    try:
        with open(path_to_articles, 'r') as file:
            data = json.load(file)

        # Process articles with the specified chunking logic
        result = process_articles(data)

        with open(output_path, 'w', encoding='utf-8') as output_file:
            json.dump(result, output_file, ensure_ascii=False, indent=4)

        print(f"Chunked articles saved to {output_path}")

    except json.JSONDecodeError as e:
        print(f"Error decoding JSON: {e}")
    except FileNotFoundError as e:
        print(f"File not found: {e}")

chunk_articles("sample_json_data.json")