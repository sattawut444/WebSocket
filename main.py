import requests
import time
import pickle
import json
import pandas as pd
import datetime
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from mongoengine import connect, Document, StringField, IntField, DateTimeField, ListField

# เชื่อมต่อกับฐานข้อมูล MongoDB
connect('webScraping', host='10.100.100.28', port=27017)

# สร้างโมเดลสำหรับ Facebook Group postName
class FacebookGroup(Document):
    user = StringField()    # ชื่อผู้โพสต์
    postName = StringField()    # ชื่อโพสต์
    comment = ListField(StringField()) # ข้อความความคิดเห็น
    img = ListField(StringField()) # URL ของรูปภาพ
    totalLikes = IntField() # จำนวนไลค์
    totalShare = IntField() # จำนวนแชร์
    totalComment = IntField() # จำนวนความคิดเห็น
    created_at = DateTimeField(default=datetime.datetime.utcnow)  # วันที่และเวลาที่สร้างโพสต์
    updated_at = DateTimeField(default=datetime.datetime.utcnow)  # วันที่และเวลาที่อัปเดตโพสต์

# 🔹 ตั้งค่า Selenium
options = Options()
options.add_argument("--disable-notifications")
# options.add_argument("--headless")  
# options.add_argument("--disable-blink-features=AutomationControlled")
# options.add_argument("--disable-gpu")
# options.add_argument("--no-sandbox")
# options.add_argument("--disable-dev-shm-usage")

# 🔹 เปิด Chrome Driver
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

group_url = "https://www.facebook.com/groups/1295064608464034"  # 🔹 เปลี่ยนเป็น URL ของกลุ่ม
driver.get(group_url)
time.sleep(5)

time.sleep(5)

# 🔹 กรอกอีเมลและรหัสผ่าน
WebDriverWait(driver, 10)
email = driver.find_element(By.XPATH, '/html/body/div[1]/div/div[1]/div/div[5]/div/div/div[1]/div/div[2]/div/div/div/div[2]/form/div/div[3]/div/div/label/div/input')
email.click()
# email_str = "sattawut444@gmail.com"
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
# group_url = "https://www.facebook.com/groups/2713926928885108"  # 🔹 เปลี่ยนเป็น URL ของกลุ่ม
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

        # 🔹 ดึงยอดไลค์ (ลองใช้หลาย XPath เพื่อจับ element ที่แสดงยอดไลค์)
        like_count = 0
        xpath_options = [
            ".//span[contains(text(),'ถูกใจ') or contains(text(),'Like')]", 
            ".//a[contains(@href, '/ufi/reaction/profile/browser/')]", 
            ".//div[contains(@aria-label, 'ถูกใจ')]"
        ]
        for xp in xpath_options:
            try:
                like_element = post.find_element(By.XPATH, xp)
                # ลองอ่านจาก text หรือจาก attribute aria-label หากมี
                like_text = like_element.text or like_element.get_attribute("aria-label")
                if like_text:
                    # ตัดเอาแต่ตัวเลขออกจากข้อความ เช่น "32 ถูกใจ" หรือ "32 Likes"
                    like_count_str = ''.join(filter(str.isdigit, like_text))
                    if like_count_str:
                        like_count = int(like_count_str)
                        break  # ถ้าดึงข้อมูลได้แล้ว ให้ออกจาก loop
            except Exception as e:
                continue

        # 🔹 ดึงยอดแชร์ (ลองใช้หลาย XPath เพื่อจับ element ที่แสดงยอดแชร์)
        share_count = 0
        share_xpath_options = [
            ".//span[contains(text(),'แชร์')]", 
            ".//a[contains(@href, '/shares/')]", 
            ".//div[contains(@aria-label, 'แชร์')]"
        ]

        for xp in share_xpath_options:
            try:
                share_element = post.find_element(By.XPATH, xp)
                share_text = share_element.text or share_element.get_attribute("aria-label")
                if share_text:
                    share_count_str = ''.join(filter(str.isdigit, share_text))
                    if share_count_str:
                        share_count = int(share_count_str)
                        break  # ถ้าดึงข้อมูลได้แล้ว ให้ออกจาก loop
            except Exception as e:
                continue
        # 🔹 ดึงจำนวนความคิดเห็น
        comment_count = 0
        try:
            comment_count_element = post.find_element(By.XPATH, ".//span[contains(text(),'ความคิดเห็น')]")  # XPath สำหรับจำนวนความคิดเห็น
            comment_count_text = comment_count_element.text.strip()
            # ลองหาจำนวนความคิดเห็นจากข้อความ
            comment_count_str = ''.join(filter(str.isdigit, comment_count_text))
            if comment_count_str:
                comment_count = int(comment_count_str)
        except Exception as e:
            comment_count = 0
        

        # 🔹 บันทึกข้อมูลโพสต์
        posts_data.append({
            "ชื่อผู้โพสต์": poster_name,
            "ข้อความโพสต์": post_text,
            "ยอดไลค์": like_count,
            "ยอดแชร์": share_count,
            "รูปภาพ": image_urls,
            "ความคิดเห็น": comments,
            "จำนวนความคิดเห็น": comment_count  # บันทึกจำนวนความคิดเห็น
        })

    except Exception as e:
        print(f"❌ ดึงโพสต์ล้มเหลว: {e}")

# 🔹 ปิดเบราว์เซอร์
driver.quit()

# 🔹 แสดงผลลัพธ์
for post in posts_data:
    # ตรวจสอบว่ามีโพสต์นี้ในฐานข้อมูลหรือไม่ (เช็คจาก postName)
    existing_post = FacebookGroup.objects(postName=post['ข้อความโพสต์']).first()
    if existing_post:
        # 🔹 ถ้ามีอยู่แล้ว → อัปเดตข้อมูล
        existing_post.update(
            set__comment=post['ความคิดเห็น'],
            set__img=post['รูปภาพ'],
            set__totalLikes=post['ยอดไลค์'],
            set__totalShare=post['ยอดแชร์'],
            set__totalComment=post['จำนวนความคิดเห็น'],
            set__updated_at=datetime.datetime.utcnow()  # อัปเดตเวลาล่าสุด
        )
        print(f"🔄 อัปเดตโพสต์: {post['ข้อความโพสต์']}")
    else:
        # เพิ่มข้อมูลใหม่
        new_post = FacebookGroup(
            user = post['ชื่อผู้โพสต์'],
            postName = post['ข้อความโพสต์'],
            comment = post['ความคิดเห็น'],
            img = post['รูปภาพ'],
            totalLikes = post['ยอดไลค์'],
            totalShare = post['ยอดแชร์'],
            totalComment = post['จำนวนความคิดเห็น']
        )
        new_post.save()

    print(f"👤 ชื่อผู้โพสต์: {post['ชื่อผู้โพสต์']}")
    print(f"📝 ข้อความโพสต์: {post['ข้อความโพสต์']}")
    print(f"🖼 รูปภาพ: {post['รูปภาพ']}")
    print(f"💬 ความคิดเห็น ({len(post['ความคิดเห็น'])}): {post['ความคิดเห็น']}")
    print(f"👍 ยอดไลค์: {post['ยอดไลค์']}")
    print(f"🔁 ยอดแชร์: {post['ยอดแชร์']}")
    print(f"📊 จำนวนความคิดเห็น: {post['จำนวนความคิดเห็น']}")  # แสดงจำนวนความคิดเห็น
    
