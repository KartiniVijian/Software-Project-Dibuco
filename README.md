# NYT Segmentation Project

**Customer**: DIBUCO

---

## 🧠 Project Overview

The customer needs a system to efficiently retrieve and analyze unstructured data from the *New York Times* Telegram channel.  
Currently, no AI-based techniques (such as segmentation, sentiment analysis or entity recognition) are applied, which results in slow insight generation and limited ability to follow trends or public sentiment.

This project solves that by implementing an AI-based data retrieval and segmentation pipeline.

---

## 🎯 Objectives

- Build a **Retrieval-Augmented Generation (RAG)** pipeline to ingest NYT Telegram data.
- Retrieve historical messages (1 year) and enrich them with metadata.
- Clean, transform and segment the data (max. 512 tokens per segment).
- Apply **sentiment analysis**, **entity recognition**, and **keyword tagging**.
- Store enriched segments in a **vector database** (JSON format).
- Provide REST APIs and command-line tools for data retrieval and maintenance.

---

## ⚙️ Technologies Used

| Component | Language | Tools/Frameworks |
|----------|----------|------------------|
| Data Retrieval | Python | python-telegram-bot, BeautifulSoup |
| Data Processing / NLP | Python | pandas, spaCy, Transformers |
| Database & API | Java | Spring Boot, Hibernate, JPA |
| Storage | SQL | PostgreSQL / MySQL |
| Deployment | — | Docker |

---

## 📦 Deliverables

- ✅ Data Retrieval & ETL Pipeline  
- ✅ Segmentation, Entity Recognition, and Sentiment Analysis  
- ✅ Enriched JSON Output  
- ✅ Vector Database Storage  
- ✅ Technical Documentation (architecture & usage)

---

## 🚫 Out of Scope

- Real-time data processing (batch only)
- User interface (no GUI)
- Data older than 1 year
- Model training or fine-tuning
- Media (images, video, audio)
- Security, authentication, or compliance features

---

## 🔌 Interfaces

- REST API for data querying  
- Command-line tools for maintenance / batch execution  
- JSON output (for downstream consumption)

---
