import json
import re
import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer
import nltk

stop_words = set(stopwords.words('english'))
lemmatizer = WordNetLemmatizer()

# Helper function to clean and preprocess the text
def preprocess_text(text):
    # Removes special characters and HTML tags
    text = re.sub(r'<.*?>', '', text)  # Remove HTML tags
    text = re.sub(r'[\\/"\']', ' ', text)  # Remove backslashes, quotes, and newlines
    text = re.sub(r'[^a-zA-Z0-9\s]', '', text)  # Remove non-alphanumeric characters

    # Converts to lowercase
    text = text.lower()

    # Tokenizes text to split into separate words
    try:
        tokens = word_tokenize(text)
    except LookupError as e:
        print(f"Error in tokenization: {e}")
        return ""

    # Removes stop words that have no bearing in the sentiment analysis
    tokens = [word for word in tokens if word not in stop_words]

    # Lemmatizes the text/convert to root words
    tokens = [lemmatizer.lemmatize(word) for word in tokens]

    # Joins tokens back to string with spaces in between words
    return ' '.join(tokens)


class SentimentAnalyzer:
    # Initializes analyzer, library objects and array of nostalgic vocabulary
    def __init__(self, input_file, output_file):
        self.analyzer = SentimentIntensityAnalyzer()
        self.nostalgic_keywords = [
            "nostalgia", "classic", "timeless", "throwback", "old-school", "vintage", "retro", "memory",
            "past", "golden age", "legendary", "iconic", "childhood", "revisit", "reminiscent", "old favorite",
            "memorable", "rekindle", "beloved", "favorite from the past", "rewind", "yesteryear",
            "familiar", "evergreen", "cherished", "cultural milestone", "remake of a classic", "sentimental",
            "nostalgic feel", "return to", "historical", "remake", "back in the day", "generations", "flashback",
            "time capsule", "blast from the past", "iconic moments", "rekindle memories", "revisit old times",
            "past generations", "old memories"
        ]
        self.input_file = input_file
        self.output_file = output_file

    # Loads reviews from a JSON file of reviews list
    def load_reviews(self):
        try:
            with open(self.input_file, 'r', encoding='utf-8') as file:
                data = json.load(file)
            print(f"Successfully loaded {len(data)} reviews from {self.input_file}.")
            return data
        except FileNotFoundError:
            print(f"Error: File {self.input_file} not found.")
            return []

    # Analyzes the sentiment of the given text based on polarity scores
    def analyze_sentiment(self, text):
        sentiment_score = self.analyzer.polarity_scores(text)
        if sentiment_score['compound'] >= 0.05:
            return 'Positive'
        elif sentiment_score['compound'] <= -0.05:
            return 'Negative'
        else:
            return 'Neutral'

    # Detects nostalgia related keywords in each review to analyze whether nostalgic sentiments lie there
    def detect_nostalgia(self, text):
        for keyword in self.nostalgic_keywords:
            if re.search(rf"\b{keyword}\b", text, re.IGNORECASE):
                return True
        return False

    # Processws reviews for sentiment and nostalgia analysis
    def process_reviews(self, data):
        if not data:
            print("No data to process.")
            return {}

        results = {}
        print("Starting sentiment and nostalgia analysis...")
        for index, entry in enumerate(data):
            movie_title = entry.get('Movie Title', 'Unknown Title')
            review = entry.get('Review', '')

            if not review:
                print(f"Warning: Empty review for movie {movie_title} at index {index}.")
                continue

            # Runs preprocessing and cleaning helper function on each review
            clean_review = preprocess_text(review)

            sentiment = self.analyze_sentiment(clean_review)
            is_nostalgic = self.detect_nostalgia(clean_review)

            if movie_title not in results:
                results[movie_title] = {
                    'Positive': 0,
                    'Negative': 0,
                    'Neutral': 0,
                    'Nostalgic': 0,
                    'Total Reviews': 0
                }

            results[movie_title][sentiment] += 1
            results[movie_title]['Nostalgic'] += int(is_nostalgic)
            results[movie_title]['Total Reviews'] += 1
            
            # Posts progress update every 10 reviews
            if index % 10 == 0:  
                print(f"Processed {index + 1}/{len(data)} reviews...")

        print("Analysis complete.")
        return results

    # Saves results to a JSON file using pandas
    def save_results(self, results):
        try:
            records = [
                {"Movie Title": title, **data}
                for title, data in results.items()
            ]
            df = pd.DataFrame(records)

            df.to_json(self.output_file, orient='records', indent=4)
            print(f"Results successfully saved to {self.output_file}.")
        except Exception as e:
            print(f"Error: Failed to save results to {self.output_file}. {e}")

    # Main method to begin the sentiment analysis process
    def run(self):
        reviews_data = self.load_reviews()
        if reviews_data:
            analysis_results = self.process_reviews(reviews_data)
            self.save_results(analysis_results)
        else:
            print("No reviews processed due to errors in loading.")


if __name__ == "__main__":    
    # Input and output file paths
    input_file = 'imdb_reviews.json'
    output_file = 'sentiment_analysis_results.json'
    
    # Initializes and runs the analyzer
    analyzer = SentimentAnalyzer(input_file, output_file)
    analyzer.run()