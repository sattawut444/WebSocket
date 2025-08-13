import requests
import time
import pickle
import json
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# 🔹 ตั้งค่า Selenium
options = Options()
# options.add_argument("--headless")  
# options.add_argument("--disable-blink-features=AutomationControlled")
# options.add_argument("--disable-gpu")
# options.add_argument("--no-sandbox")
# options.add_argument("--disable-dev-shm-usage")

# 🔹 เปิด Chrome Driver
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

# 🔹 ไปที่กลุ่ม Facebook ที่ต้องการดึงข้อมูล
url_demo = "http://google.com/"
driver.get(url_demo)
WebDriverWait(driver, 10)

group_url = "https://www.facebook.com/groups/1295064608464034"  # 🔹 เปลี่ยนเป็น URL ของกลุ่ม
driver.get(group_url)

group_url = "https://www.facebook.com/groups/1295064608464034"  # 🔹 เปลี่ยนเป็น URL ของกลุ่ม
driver.get(group_url)
time.sleep(5)

driver.refresh()
time.sleep(5)
# group_url = "https://www.facebook.com/groups/1295064608464034"  # 🔹 เปลี่ยนเป็น URL ของกลุ่ม
# driver.get(group_url)
# time.sleep(5)
# group_url = "https://www.facebook.com/groups/1295064608464034"  # 🔹 เปลี่ยนเป็น URL ของกลุ่ม
# driver.get(group_url)
# time.sleep(5)

# time.sleep(5)

# clickable_element = driver.find_element(By.XPATH, '//div/div[1]/div/div[5]/div/div/div[1]/div/div[2]/div/div/div/div[1]/div/i')
# clickable_element.click()

# 🔹 กรอกอีเมลและรหัสผ่าน
WebDriverWait(driver, 10)
email = driver.find_element(By.XPATH, '/html/body/div[1]/div/div[1]/div/div[5]/div/div/div[1]/div/div[2]/div/div/div/div[2]/form/div/div[3]/div/div/label/div/input')
email.click()
email_str = "sattawoot41@hotmail.com"
for char in email_str:
    email.send_keys(char)
    time.sleep(0.5)  # หน่วงเวลาเล็กน้อยระหว่างการพิมพ์แต่ละตัว

WebDriverWait(driver, 10)
password = driver.find_element(By.XPATH, '/html/body/div[1]/div/div[1]/div/div[5]/div/div/div[1]/div/div[2]/div/div/div/div[2]/form/div/div[4]/div/div/label/div/input')
password.click()

# 🔹 ส่งรหัสผ่านทีละตัวอักษร
password_str = "SuckSeed112520"  # 🔹 เปลี่ยนเป็นรหัสผ่านของคุณ
for char in password_str:
    password.send_keys(char)
    time.sleep(0.5)  # หน่วงเวลาเล็กน้อยระหว่างการพิมพ์แต่ละตัว

time.sleep(5)
btnLogin = driver.find_element(By.XPATH, '/html/body/div[1]/div/div[1]/div/div[5]/div/div/div[1]/div/div[2]/div/div/div/div[2]/form/div/div[5]')
btnLogin.click()

WebDriverWait(driver, 10)
time.sleep(60)

group_url = "https://www.facebook.com/groups/1295064608464034"  # 🔹 เปลี่ยนเป็น URL ของกลุ่ม
driver.get(group_url)
WebDriverWait(driver, 10)

# 🔹 เลื่อนหน้าจอเพื่อโหลดโพสต์ทั้งหมด (เพิ่ม scroll count)
scroll_count = 60  # 🔹 เพิ่มจำนวนครั้งที่เลื่อน เพื่อให้โหลดโพสต์มากขึ้น
for _ in range(scroll_count):
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(2)

# 🔹 รอให้โพสต์โหลด
WebDriverWait(driver, 10).until(
    EC.presence_of_element_located((By.XPATH, "//div[@role='article']"))
)

# 🔹 ดึงโพสต์ทั้งหมด
posts_data = []
post_elements = driver.find_elements(By.XPATH, "//div[@role='article']")  # 🔹 ดึงโพสต์ทั้งหมดในหน้า

for index, post in enumerate(post_elements, 1):
    try:
        # 🔹 ทำให้โพสต์นี้อยู่ในหน้าจอเพื่อให้โหลดข้อมูลครบ
        driver.execute_script("arguments[0].scrollIntoView();", post)
        time.sleep(1)
        
        # 🔹 ดึงชื่อของคนโพสต์ (อัปเดต XPath)
        try:
            name_element = post.find_element(By.XPATH, ".//h2//span//a | .//h3//span//a | .//strong//a") 
            poster_name = name_element.text.strip()
        except:
            poster_name = "ไม่พบชื่อ"

        # 🔹 ดึงข้อความโพสต์
        try:
            post_text_element = post.find_element(By.XPATH, ".//div[@data-ad-comet-preview='message']")
            post_text = post_text_element.text.strip()
        except:
            post_text = "ไม่มีข้อความ"

        # 🔹 ดึง URL รูปภาพในโพสต์ (ถ้ามี)
        image_urls = []
        try:
            image_elements = post.find_elements(By.XPATH, ".//img[contains(@src, 'scontent')]")
            for image_element in image_elements:
                image_url = image_element.get_attribute("src")
                image_urls.append(image_url)
        except:
            image_urls = ["ไม่มีรูปภาพ"]

        # 🔹 ดึงความคิดเห็น (ถ้ามี)
        comments = []
        try:
            comment_elements = post.find_elements(By.XPATH, ".//div[@role='article']//div[contains(@dir, 'auto')]")
            for comment in comment_elements:
                comment_text = comment.text.strip()
                if comment_text:
                    comments.append(comment_text)
        except:
            comments = []

        # 🔹 บันทึกข้อมูลโพสต์
        posts_data.append({
            "โพสต์ที่": index,
            "ชื่อผู้โพสต์": poster_name,
            "ข้อความโพสต์": post_text,
            "รูปภาพ": image_urls,
            "ความคิดเห็น": comments
        })

    except Exception as e:
        print(f"❌ ดึงโพสต์ล้มเหลว: {e}")

# 🔹 ปิดเบราว์เซอร์
driver.quit()

# 🔹 แสดงผลลัพธ์
for post in posts_data:
    print(f"\n📌 โพสต์ที่ {post['โพสต์ที่']}")
    print(f"👤 ชื่อผู้โพสต์: {post['ชื่อผู้โพสต์']}")
    print(f"📝 ข้อความโพสต์: {post['ข้อความโพสต์']}")
    print(f"🖼 รูปภาพ: {post['รูปภาพ']}")
    print(f"💬 ความคิดเห็น ({len(post['ความคิดเห็น'])}): {post['ความคิดเห็น']}")
    
for index, post in enumerate(posts_data, 1):
    # แปลงข้อมูลโพสต์ในแต่ละรอบเป็น DataFrame
    df = pd.DataFrame([post])  # ใช้ข้อมูลของโพสต์ที่อยู่ใน list
    file_name = f"facebook_post_{index}.csv"  # สร้างชื่อไฟล์ตามลำดับ
    df.to_csv(file_name, index=False, encoding="utf-8-sig")  # บันทึกเป็นไฟล์ CSV
