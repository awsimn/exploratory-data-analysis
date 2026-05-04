# Sentimental-IMDB: Automated NLP Pipeline for Cinematic Sentiment Analysis

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![NLP-VADER](https://img.shields.io/badge/NLP-VADER-green.svg)](https://github.com/cjhutto/vaderSentiment)
[![Scraping-Playwright](https://img.shields.io/badge/Scraping-Playwright-orange.svg)](https://playwright.dev/)

An end-to-end data engineering and natural language processing pipeline designed to extract, process, and quantify audience sentiment from the IMDB Top 250 movies. This project leverages modern web automation and rule-based sentiment analysis to provide deep insights into cinematic reception and "nostalgia" trends.

## 🚀 System Architecture

The pipeline is divided into three distinct phases: **Data Acquisition**, **NLP Preprocessing & Sentiment Quantification**, and **Exploratory Data Analysis**.

### 1. Data Acquisition (Web Automation)
- **Engine**: Developed using `Playwright` for robust, headless/headed browser automation.
- **Strategy**: Navigates IMDB title references, bypasses dynamic content loading via automated DOM interaction (button triggers), and extracts review corpora using precise XPath selectors.
- **Scalability**: Handles large-scale data extraction from the Top 250 list, converting raw HTML content into structured JSON datasets.

### 2. NLP Pipeline & Sentiment Modeling
The core analysis engine (`sentiment_analysis.py`) implements a multi-stage linguistic processing workflow:
- **Text Normalization**: Regex-driven sanitization for HTML stripping and non-alphanumeric noise reduction.
- **Tokenization**: Segmenting corpora into discrete linguistic units using `nltk.word_tokenize`.
- **Lemmatization**: Reducing words to their canonical base forms via `WordNetLemmatizer` for semantic consistency.
- **VADER Sentiment Analysis**: Utilizes the *Valence Aware Dictionary and sEntiment Reasoner* to compute compound polarity scores, categorizing reviews into Positive, Negative, or Neutral vectors.
- **Nostalgia Detection**: A heuristic-based approach using curated linguistic patterns to identify nostalgic sentiment in audience feedback.

### 3. Exploratory Data Analysis (EDA)
- **Environment**: Jupyter Notebook (`EDA.ipynb`).
- **Visualization**: Statistical breakdowns of sentiment distribution across movie genres and years.
- **Correlation**: Analyzing the relationship between IMDB ratings and the quantitative sentiment derived from user reviews.

## 🛠️ Technical Stack

- **Languages**: Python
- **Automation**: Playwright (Browser Automation)
- **NLP**: NLTK (Natural Language Toolkit), VADER Sentiment
- **Data Analysis**: Pandas, NumPy
- **Storage**: Structured JSON & CSV

## 📥 Installation & Usage

### Prerequisites
Ensure you have Python 3.8+ and the Playwright browser binaries installed.

```bash
# Clone the repository
git clone https://github.com/your-repo/sentimental-imdb.git

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium
```

### Execution Flow
1. **Scrape Metadata**: `python scrape_top_250.py` (Generates movie lists)
2. **Extract Reviews**: `python scrape_reviews.py` (Downloads review corpora)
3. **Analyze Sentiment**: `python sentiment_analysis.py` (Computes NLP metrics)
4. **Explore Data**: Open `EDA.ipynb` for visualization.

## 📊 Performance & Accuracy
The system utilizes VADER, which is specifically tuned for social media and review-style text. By incorporating **lemmatization** and **stop-word removal**, the pipeline minimizes noise, ensuring that the sentiment scores reflect the core emotional intent of the reviewer.

---
*Developed for cinematic data science and sentiment research.*
