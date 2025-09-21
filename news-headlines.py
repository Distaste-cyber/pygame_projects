from selenium import webdriver
import pandas as pd

from selenium.webdriver.firefox.service import Service
from selenium.webdriver.firefox.options import Options

website = "https://www.thesun.co.uk/sport/football/"

# headless mode

options = Options()
options.add_argument("--headless")


driver = webdriver.Firefox(options=options)

driver.get(website)

xpath = '//div[@class="teaser__copy-container"]'

containers = driver.find_elements(by="xpath", value=xpath)

titles = []
subtitles = []
links = []


for container in containers:
    title = container.find_element(by="xpath", value="./a/span").text
    subtitle = container.find_element(by="xpath", value="./a/h3").text
    link = container.find_element(by="xpath", value="./a").get_attribute("href")
    titles.append(title)
    subtitles.append(subtitle)
    links.append(link)

my_dict = {
    'titles': titles,
    'subtitles': subtitles,
    'links': links,
}

df_headlines = pd.DataFrame(my_dict)
df_headlines.to_csv('headlines-headless.csv')

driver.quit()