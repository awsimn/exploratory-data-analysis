import pandas as pd
import time
from playwright.sync_api import sync_playwright

class IMDBReviewsScraper:
    def __init__(self, input_csv, output_json):
        self.input_csv = input_csv
        self.output_json = output_json
        self.reviews_data = []

    # Initializes and launches chromium browser instance via playwright
    def start_running_browser(self):
        try:
            playwright = sync_playwright().start()
            self.browser = playwright.chromium.launch(headless=False)
            self.page = self.browser.new_page()
        except Exception as e:
            print(f"Error starting the browser: {e}")
            raise

    # Extracts the reference code from the movie URL inside CSV file.
    def extract_reference_code(self, url):
        try:
            return url.split("/title/")[1].split("/")[0]
        except IndexError:
            print(f"Error extracting reference code from URL: {url}")
            return None

    # Scrapes reviews for a given movie by locating them all via XPath.
    def scrape_t50_reviews(self, movie_title, reference_code):
        reviews_url = f"https://www.imdb.com/title/{reference_code}/reviews/?spoilers=EXCLUDE"
        print(f"Scraping reviews for: {movie_title} ({reviews_url})")

        try:
            self.page.goto(reviews_url)
            self.page.wait_for_selector("//button[span[contains(text(), 'All')]]", timeout=10000)
            # Clicks the all button, making the page load all reviews dynamically
            load_reviews_btn = self.page.locator("//span[contains(@class, 'ipc-see-more')]/button[span/span[contains(text(), 'All')]]")
            load_reviews_btn.click()
            time.sleep(7)

            review_elements = self.page.locator("//div[@class='ipc-html-content ipc-html-content--base' and @role='presentation']")
            review_count = review_elements.count()

            print(f"Found {review_count} reviews for {movie_title}.")

            review_count = min(review_count, 125)

            for i in range(review_count):
                review_text = review_elements.nth(i).text_content()
                if review_text:
                    # Removes any leading or ending whitespaces
                    review_text = review_text.strip() 
                    print(review_text)
                else:
                    review_text = None
                self.reviews_data.append({
                    "Movie Title": movie_title,
                    "Link Reference Code": reference_code,
                    "Review": review_text
                })

        except Exception as e:
            print(f"Error scraping reviews for {movie_title}: {e}")

    # Main method to scrape data. Starts browser, reads links from csv followed by navigation to link and then review scraping.
    def scrape(self):
        try:
            self.start_running_browser()

            # Reads the input CSV and selects the top 50 at the start of the file
            movies = pd.read_csv(self.input_csv).head(50)

            for _, row in movies.iterrows():
                movie_title = row.get("Title", None)
                movie_url = row.get("Link", None)

                if movie_title and movie_url:
                    reference_code = self.extract_reference_code(movie_url)
                    if reference_code:
                        self.scrape_t50_reviews(movie_title, reference_code)
                else:
                    print(f"Skipping row with missing data: {row}")

        except Exception as e:
            print(f"Error during scraping: {e}")
        finally:
            self.browser.close()

    # First converts data into a pandas dataframe before storing it into a JSON file
    def save_to_json(self):
        try:
            df = pd.DataFrame(self.reviews_data)
            df.to_json(self.output_json, orient="records", indent=4)
            print(f"Reviews have been saved to '{self.output_json}'")
        except Exception as e:
            print(f"Error saving to JSON: {e}")

if __name__ == "__main__":
    scraper = IMDBReviewsScraper("imdb_top_250_movies.csv", "imdb_reviews.json")
    scraper.scrape()
    scraper.save_to_json()