import pandas as pd
import time
from playwright.sync_api import sync_playwright

class IMDBT250Scraper:
    def __init__(self, url, output_csv):
        self.url = url
        self.output_csv = output_csv
        self.movie_data = []

    # Initializes the chromium instance via playwright and then goes to the URL provided which in this case is IMDb T250 chart.
    def start_running_browser(self):
        self.browser = sync_playwright().start().chromium.launch(headless=False)
        self.page = self.browser.new_page()
        self.page.goto(self.url)
        time.sleep(5)  # Ensure the page is fully loaded before any further interaction

    # Uses XPath of the tag inside the DOM to first locate tag, followed by extracting its text content.
    # A more specialized version of my extract_locator_attribute method
    def extract_locator_text(self, xpath):
        locator = self.page.locator(xpath)
        if locator.count()>0:
            return locator.text_content()
        else:
            return "None"

    # Uses XPath of the tag inside the DOM to first locate tag, followed by extracting a chosen attribute.
    def extract_locator_attribute(self, xpath, attribute):
        locator = self.page.locator(xpath)
        if locator.count()>0:
            return locator.get_attribute(attribute)
        else:
            return "None"

    # Scrapes movie details by locating relevant tags via XPath and then extracting text.
    def scrape_movie_details(self):
        title = self.extract_locator_text("//h3[@class='ipc-title__text prompt-title-text']")
        link = self.extract_locator_attribute(
            "//div[contains(@class, 'ipc-title') and contains(@class, 'ipc-title--baseAlt')]//a", "href"
        )
        release_date = self.extract_locator_text("//ul[@data-testid='btp_ml']/li[1]")
        duration = self.extract_locator_text("//ul[@data-testid='btp_ml']/li[2]")
        star_rating = self.extract_locator_text("//div[@data-testid='btp_rt']//span[@class='ipc-rating-star--rating']")
        age_rating = self.extract_locator_text("//ul[@data-testid='btp_ml']/li[3]")

        # Collects genres
        genres = self.extract_locator_text("//ul[@data-testid='btp_gl']/li[1]")
        for i in range(2, 4):  # Check for up to 3 genre fields which if found then add to genres
            genre_locator = f"//ul[@data-testid='btp_gl']/li[{i}]"
            genre = self.extract_locator_text(genre_locator)
            if genre != "None":
                genres += f"||{genre}"

        director = self.extract_locator_text("//div[@data-testid='p_ct_dr']//ul//li[1]//a")

        # Aggregates and return movie details
        return {
            "Title": title,
            "Link": f"https://www.imdb.com{link}" if link != "None" else "None",
            "Release Date": release_date,
            "Duration": duration,
            "Star Rating": star_rating,
            "Age Rating": age_rating,
            "Genres": genres,
            "Director": director,
        }

    # Main method to scrape data. Uses xPath extracted from buttons to click pop up buttons and then extract information from pop up.
    def begin_scraping_t250(self):
        try:
            self.start_running_browser()
            buttons = self.page.locator(
                "//button[@class='ipc-icon-button cli-info-icon ipc-icon-button--base ipc-icon-button--onAccent2']"
            )

            print(f"Found {buttons.count()} movies to scrape.")

            for i in range(buttons.count()):
                try:
                    button = buttons.nth(i)
                    button.scroll_into_view_if_needed()
                    button.click()

                    # Scrapes and stores movie details for current button pop up instance
                    movie_details = self.scrape_movie_details()
                    self.movie_data.append(movie_details)

                    # Checks if everything is being scraped correctly
                    print(f"({i + 1}) Scraped: {movie_details}")

                    # Closes the pop-up to safely move on to next button instance
                    self.page.locator(
                        "//button[@class='ipc-icon-button ipc-icon-button--baseAlt ipc-icon-button--onBase']"
                    ).click()
                except Exception as e:
                    print(f"Error scraping movie {i + 1}: {e}")
                    continue
        except Exception as e:
            print(f"Error initializing scraper: {e}")
        finally:
            self.browser.close()

    # Converts scraped data into a pandas dataframe before converting it into a csv file and saving in current directory.
    def save_to_csv(self):
        df = pd.DataFrame(self.movie_data)
        df.to_csv(self.output_csv, index=False)
        print(f"Data has been saved to '{self.output_csv}'")

if __name__ == "__main__":
    scraper = IMDBT250Scraper("https://www.imdb.com/chart/top", "imdb_top_250_movies.csv")
    scraper.begin_scraping_t250()
    scraper.save_to_csv()