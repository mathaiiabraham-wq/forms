from selenium.webdriver.support.expected_conditions import presence_of_element_located

responder="https://docs.google.com/forms/d/e/1FAIpQLSc-Lv8jH8aFnP-KpsshspVyzvUGVCHh8cz6KQpvcTljYOMAqw/viewform?usp=publish-editor"
from data import HomeInfo
import requests
from selenium import webdriver
from selenium.common import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.support.ui import WebDriverWait
from bs4 import BeautifulSoup
url="https://appbrewery.github.io/Zillow-Clone/"
header={
"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36",
    "Accept":"text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7"
}
response=requests.get(url=url,headers=header)
soup=BeautifulSoup(response.text,"html.parser")
all_parent=soup.select(selector="#grid-search-results ul.List-c11n-8-84-3-photo-cards li.ListItem-c11n-8-84-3-StyledListCardWrapper")
print(len(all_parent))
info_list=[]
for list_item in all_parent:
    # print(list_item)
    price=list_item.select_one(selector='div.StyledCard-c11n-8-84 div.PropertyCardWrapper span').text
    stripped=price.strip("+/mo").strip("+ 1 bd")
    print(stripped)
    link_element=list_item.select_one(selector="div.StyledPropertyCardDataWrapper a")
    link=link_element.get("href")
    # print(link)
    address=link_element.find(name="address").text.strip().replace("|","")
    # print(address)
    item=HomeInfo(address,link,stripped)
    info_list.append(item)
total_number=len(info_list)
# print(info_list[0].price)
chrome_options=webdriver.ChromeOptions()
chrome_options.add_experimental_option("detach",True)
driver=webdriver.Chrome(options=chrome_options)
driver.get(url=responder)
wait=WebDriverWait(driver,6)
first_submit_btn=wait.until(ec.element_to_be_clickable((By.XPATH,'//*[@id="mG61Hd"]/div[2]/div/div[3]/div[1]/div[1]/div')))
# try:
#     all_input_elements=wait.until(ec.presence_of_all_elements_located((By.CSS_SELECTOR,"div.Xb9hP input")))
# except TimeoutException:
#     time.sleep(5)
#     all_input_elements=wait.until(ec.presence_of_all_elements_located((By.CSS_SELECTOR,"div.Xb9hP input")))
current_working_number=0
def submit_response():
    global current_working_number
    # time.sleep(3)
    while current_working_number+1<total_number+1:
        print(f"working on # {current_working_number+1} form" )
        submit_btn = wait.until(
            ec.element_to_be_clickable((By.XPATH, '//*[@id="mG61Hd"]/div[2]/div/div[3]/div[1]/div[1]/div')))
        all_input_elements = wait.until(ec.presence_of_all_elements_located((By.CSS_SELECTOR, "div.Xb9hP input")))
        address_input=all_input_elements[0]
        wait.until(ec.element_to_be_clickable(address_input))
        address_input.clear()
        address_input.click()
        address_input.send_keys(info_list[current_working_number].address)
        print(info_list[current_working_number].address)


        price_input=all_input_elements[1]
        wait.until(ec.element_to_be_clickable(price_input))
        price_input.clear()
        price_input.click()
        price_input.send_keys(info_list[current_working_number].price)


        link_input=all_input_elements[2]
        wait.until(ec.element_to_be_clickable(link_input))
        link_input.clear()
        link_input.click()
        link_input.send_keys(info_list[current_working_number].link)

        submit_btn.click()
        submit_another=wait.until(presence_of_element_located((By.LINK_TEXT,"Submit another response")))
        submit_another.click()
        print(f"#{current_working_number+1} form submitted successfully")
        current_working_number+=1

    # time.sleep(2)

def wrapper(fun,retries,description):

    for i in range (retries):
        print(f"#{i+1}th attempt to {description}")
        if i!=0:
            print("\n"*10)
            print(f"error happened at {current_working_number+1}\nretrying..")
        try:
            fun()
            return
        except TimeoutException:
            if i==retries-1:
                print("all tries failed")
                raise

wrapper(submit_response,retries=3,description="submit")

driver.quit()