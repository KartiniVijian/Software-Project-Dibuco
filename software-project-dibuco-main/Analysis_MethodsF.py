#!/usr/bin/env python
# coding: utf-8

# # Imports

# In[21]:


##imports

from transformers import pipeline
import re

import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.probability import FreqDist
from nltk import word_tokenize, pos_tag, ne_chunk
from nltk.tree import Tree
from nltk.corpus.reader.wordlist import WordListCorpusReader

import json
import spacy 


# In[22]:


# Download necessary NLTK resources (run once)
nltk.download('punkt')
nltk.download('stopwords')
nltk.download('averaged_perceptron_tagger')
nltk.download('maxent_ne_chunker')
nltk.download('words')
nltk.download('punkt_tab')
nltk.download('averaged_perceptron_tagger_eng')
nltk.download('maxent_ne_chunker_tab')


# # Reading JSON 

# In[3]:


# Load JSON data
file_path = "nyt_articles_chunked.json"
with open(file_path, "r",encoding="utf-8") as file:
    data = json.load(file)


# # NER Analysis

# In[6]:


##updated method
def extract_named_entities(text_chunk):
    
    # Perform Named Entity Recognition (NER)
    nlp = spacy.load("en_core_web_sm")  # Load SpaCy's English model
    ner_results = set()

    doc = nlp(text_chunk)
    # List of entity types to exclude (DATE, ORDINAL, CARDINAL)
    excluded_labels = {"DATE", "ORDINAL", "CARDINAL","WORK_OF_ART","TIME","MONEY"}


    # Filter out unwanted entity types (DATE, ORDINAL, CARDINAL) and remove duplicates
    entities = set({  # Use a set to deduplicate entities
        (ent.text, ent.label_)  # Unique entities are based on text and label
        for ent in doc.ents
        if ent.label_ not in excluded_labels
    })
     # Convert back to a list of dictionaries for consistency
    entities = [{'text': text, 'label': label} for text, label in entities]
    
    return entities


# # Sentiment Analysis

# In[8]:


def extract_sentiment_analysis(text_chunk):
    classifier = pipeline("sentiment-analysis",model="distilbert/distilbert-base-uncased-finetuned-sst-2-english")
    sentiment = classifier(text_chunk)
    results = sentiment[0]
    return results


# # Keyword/Phrase analysis

# In[11]:


# Step 2: Define a function to extract keywords from each paragraph using NLTK
def extract_keywords(text_chunk, num_keywords=8):
    stop_words = set(stopwords.words('english'))  # Get the list of stopwords
    
    paragraph_keywords = []
    
    # Add specific words to exclude
    custom_exclusions = {"mr", "mrs", "ms", "dr", "sir"}  # Add other undesired terms here
    
    # Step 3: Tokenize the paragraph into words
    words = word_tokenize(text_chunk)
        
    # Step 4: Remove stopwords and non-alphabetic words
    filtered_words = [word.lower() for word in words if word.isalpha() and word.lower() not in stop_words and word.lower() not in custom_exclusions]
        
    # Step 5: POS tagging to get nouns and adjectives (important for keywords)
    tagged_words = pos_tag(filtered_words)
    
    # Step 6: Filter for nouns and adjectives (NN, NNS, NNP, NNPS, JJ, JJR, JJS)
    keywords = [word for word, tag in tagged_words if tag.startswith('NN') or tag.startswith('JJ')]
        
    # Step 7: Frequency distribution of keywords
    fdist = FreqDist(keywords)
        
    # Get top N keywords
    top_keywords = [keyword for keyword, _ in fdist.most_common(num_keywords)]
        
    paragraph_keywords.append(top_keywords)
    
    return paragraph_keywords


# # Update "data" with analysis outputs

# In[23]:


# Process each record and add named entities to metadata
for record in data:
    text_chunk = record.get("chunk")
    
    ## running NER method on data
    ner_entities = extract_named_entities(text_chunk)
    
    ## running NER method on data V2
    ner_entitiesV2 = extract_named_entities_V2(text_chunk)
    
    ##running Sentiment method on data
    sentiment_output = extract_sentiment_analysis(text_chunk)
    
    ##running Keyword method on data
    keyword_output = extract_keywords(text_chunk)
    
    # Add NER, Sentiment, & Keyword/Phrases fields to metadata
    if "metadata" not in record:
        record["metadata"] = {}
    record["metadata"]["NER"] = ner_entities
    record["metadata"]["Sentiment"] = sentiment_output
    record["metadata"]["Key Phrases"] = keyword_output


# # Creating an Updated JSON

# In[15]:


# Save the updated JSON back to a file
output_file_path = "updated_data.json"  # Replace with desired output file path
with open(output_file_path, "w", encoding="utf-8") as output_file:
    json.dump(data, output_file, indent=4, ensure_ascii=False)

##print(f"NER, Sentiment, & Keywords have been added to metadata and saved to {output_file_path}.")

