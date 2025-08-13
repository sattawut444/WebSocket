import requests
import time
import pickle
import json
import pandas as pd
import datetime
import re
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from collections import deque
from mongoengine import connect, Document, StringField, IntField, DateTimeField, ListField
import time

# เชื่อมต่อกับฐานข้อมูล MongoDB
connect('webScraping', host='10.100.100.28', port=27017)

# สร้างโมเดลสำหรับ Facebook Group postName
class FacebookGroup(Document):
    post_id = IntField()
    group_url = StringField()
    post_url = StringField()
    user = StringField()
    post_text = StringField()
    post_two = StringField()
    image_urls = ListField(StringField())
    comments = ListField(StringField())
    comments_count = IntField()
    like_count = IntField()
    share_count = IntField()
    created_at = DateTimeField(default=datetime.datetime.utcnow)  # วันที่และเวลาที่สร้างโพสต์
    updated_at = DateTimeField(default=datetime.datetime.utcnow)  # วันที่และเวลาที่อัปเดตโพสต์

# 🔹 ตั้งค่า Selenium
options = Options()
options.add_argument("--disable-notifications")
# options.add_argument("--headless")  
options.add_argument("--disable-blink-features=AutomationControlled")
# options.add_argument("--disable-gpu")
# options.add_argument("--no-sandbox")
# options.add_argument("--disable-dev-shm-usage")

# 🔹 เปิด Chrome Driver
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

group_url = "https://www.facebook.com/groups/2713926928885108"  # 🔹 เปลี่ยนเป็น URL ของกลุ่ม
driver.get(group_url)
time.sleep(5)

group_url = "https://www.facebook.com/groups/2713926928885108"  # 🔹 เปลี่ยนเป็น URL ของกลุ่ม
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

WebDriverWait(driver, 5)
time.sleep(30)

# group_urls = [
#     "https://www.facebook.com/groups/1295064608464034"
# ] # 🔹 เปลี่ยนเป็น URL ของกลุ่ม

group_urls = [
    # "https://www.facebook.com/groups/1295064608464034",
    "https://www.facebook.com/groups/2713926928885108"
] # 🔹 เปลี่ยนเป็น URL ของกลุ่ม
posts_data = []
for group_url in group_urls:
    driver.get(group_url)
    WebDriverWait(driver, 10)

    # 🔹 เลื่อนหน้าจอเพื่อโหลดโพสต์ทั้งหมด (เพิ่ม scroll count)
    scroll_count = 30  # 🔹 เพิ่มจำนวนครั้งที่เลื่อน เพื่อให้โหลดโพสต์มากขึ้น
    for _ in range(scroll_count):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)

    # 🔹 รอให้โพสต์โหลด
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.XPATH, "//div[@role='article']"))
    )

    # 🔹 ดึงโพสต์ทั้งหมด
    post_elements = driver.find_elements(By.XPATH, "//div[@role='article']")  # 🔹 ดึงโพสต์ทั้งหมดในหน้า
    post_urls = []  # 🔹 ย้ายมาประกาศก่อนเข้า loop
    for index, post in enumerate(post_elements, 1):
        try:
            # 🔹 ทำให้โพสต์นี้อยู่ในหน้าจอเพื่อให้โหลดข้อมูลครบ
            driver.execute_script("arguments[0].scrollIntoView();", post)
            time.sleep(1)

            # ค้นหาลิงก์ของโพสต์
            link_element = post.find_element(By.XPATH, ".//a[contains(@href, '/posts/') or contains(@href, '/permalink/')]")
            post_url = link_element.get_attribute("href")

            if post_url not in post_urls:  # กัน URL ซ้ำ
                post_urls.append(post_url)
                # print(f"โพสต์ที่ {index}: {post_url}")
        except:
            continue  # ข้ามถ้าไม่เจอลิงก์

    # เก็บคอมเมนต์จากทุกโพสต์
    all_comments = {}
    for index, post_url in enumerate(post_urls, 1):
        # print(f"\n🚀 โพสต์ที่.. {index}..: {post_url}")

        match = re.search(r'posts/(\d+)', post_url)
        if match:
            post_id = match.group(1)
            # print("Post ID:", post_id)
        else:
            print("ไม่พบ ID ของโพสต์")

        # เข้าไปที่โพสต์
        driver.get(post_url)
        time.sleep(5)

         # คลิกที่ "เกี่ยวข้องมากที่สุด" เพื่อเปิดเมนูตัวเลือก
        try:
            filter_button = driver.find_element(By.XPATH, ".//span[contains(text(), 'เกี่ยวข้องมากที่สุด')]")
            driver.execute_script("arguments[0].click();", filter_button)
            time.sleep(2)

            # เลือก "ความคิดเห็นทั้งหมด"
            all_comments_button = driver.find_element(By.XPATH, ".//span[contains(text(), 'ความคิดเห็นทั้งหมด')]")
            driver.execute_script("arguments[0].click();", all_comments_button)
            time.sleep(5)

        except:
            print("❌ ไม่พบตัวเลือก 'เกี่ยวข้องมากที่สุด' หรือ 'ความคิดเห็นทั้งหมด'")

        scroll_comment_count = 5  # 🔹 ปรับจำนวนครั้งที่เลื่อน (เพิ่มมากขึ้นจะโหลดคอมเมนต์มากขึ้น)
        for _ in range(scroll_comment_count):
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")  # เลื่อนลงสุด
            time.sleep(2)  # รอให้โหลดคอมเมนต์เพิ่ม

        # 🔹 ดึงชื่อของคนโพสต์ (อัปเดต XPath)
        try:
            name_element = driver.find_element(By.XPATH, ".//h2//span//a | .//h3//span//a | .//strong//a") 
            poster_name = name_element.text.strip()
        except:
            poster_name = "ไม่พบชื่อ"

        # 🔹 ดึงข้อความโพสต์
        try:
            post_text = driver.find_element(By.XPATH, ".//div[@role='article']//div[@dir='auto']").text.strip()  # ดึงข้อความโพสต์
        except Exception as e:
            post_text = 'ไม่พบชื่อโพส'

        # 🔹 ดึงรูปภาพทั้งหมดในโพสต์
        image_urls = []
        try:
            image_elements = driver.find_elements(By.XPATH, ".//img[contains(@src, 'scontent')]")
            image_urls = [img.get_attribute('src') for img in image_elements if img.get_attribute('src') is not None]
        except Exception as e:
            image_urls = []

        # ดึงคอมเมนต์
        comments = []
        try:
            comment_elements = driver.find_elements(By.XPATH, ".//div[@role='article']//div[contains(@dir, 'auto')]")
            for comment in comment_elements:
                comment_text = comment.text.strip()
                if comment_text:
                    if comment_text != post_text:
                        if comment_text not in comments:
                            comments.append(comment_text)
                            # print(f"\n🔹 comment_text: {comment_text}")
        except Exception as e:
            comments = []

        # รอให้โพสต์โหลดจนกว่าจะมีการแสดงยอดไลค์
        xpath_like = "/html/body/div[1]/div/div[1]/div/div[3]/div/div/div[1]/div[1]/div[4]/div/div/div/div/div/div/div/div/div/div/div/div/div/div/div/div/div/div/div[2]/div/div/div[4]/div/div/div[1]/div/div[1]/div/div[1]/div/span/div/span[2]/span/span"  # ใช้ XPath ที่คุณให้มา
        like_count = 0
        try:
            # รอให้ยอดไลค์โหลด
            like_element = WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.XPATH, xpath_like))
            )

            # ดึงข้อความหรือค่า attribute ที่เกี่ยวข้องกับยอดไลค์
            like_text = like_element.text or like_element.get_attribute("aria-label")

            if like_text:
                # แสดงผลยอดไลค์ที่ดึงมา
                like_count_str = ''.join(filter(str.isdigit, like_text))  # กรองเฉพาะตัวเลข
                like_count = int(like_count_str) if like_count_str else 0
            else:
                print("ไม่พบข้อมูลยอดไลค์สำหรับโพสต์นี้")
        except Exception as e:
            like_count = 0
        
        # รอให้โพสต์โหลดจนกว่าจะมีการแสดงยอดแชร์
        xpath_share = "/html/body/div[1]/div/div[1]/div/div[3]/div/div/div[1]/div[1]/div[4]/div/div/div/div/div/div/div/div/div/div/div/div/div/div/div/div/div/div[2]/div/div/div[4]/div/div/div[1]/div/div[1]/div/div[2]/div[3]/span/div/span/span"  # ใช้ XPath ที่คุณให้มา
        share_count = 0
        try:
            # รอให้ข้อมูลแชร์โหลด
            share_element = WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.XPATH, xpath_share))
            )

            # ดึงข้อความหรือค่า attribute ที่เกี่ยวข้องกับยอดแชร์
            share_text = share_element.text or share_element.get_attribute("aria-label")

            if share_text:
                # กรองเฉพาะตัวเลขจากข้อความ เช่น "แชร์ 5 ครั้ง" หรือ "Shared 5 times"
                share_count_str = ''.join(filter(str.isdigit, share_text))  # กรองเฉพาะตัวเลข
                share_count = int(share_count_str) if share_count_str else 0
            else:
                print("ไม่พบข้อมูลยอดแชร์สำหรับโพสต์นี้")
        except Exception as e:
            share_count = 0

        # ใช้ XPath ที่คุณให้มา
        xpath = "/html/body/div[1]/div/div[1]/div/div[3]/div/div/div[1]/div[1]/div[4]/div/div/div/div/div/div/div/div/div/div/div/div/div/div/div/div/div/div[2]/div/div/div[4]/div/div/div[1]/div/div[1]/div/div[2]/div[2]/span/div/span/span"
        comments_count = 0
        try:
            # รอให้ข้อมูลโหลดจนกว่าจะมีการแสดงข้อมูลที่ต้องการ
            element = WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.XPATH, xpath))
            )
            # ดึงข้อความหรือค่า attribute ที่เกี่ยวข้อง
            element_text = element.text or element.get_attribute("aria-label")

            if element_text:
                # กรองเฉพาะตัวเลขจากข้อความ เช่น "5 คอมเมนต์" หรือ "5 Comments"
                element_count_str = ''.join(filter(str.isdigit, element_text))  # กรองเฉพาะตัวเลข
                comments_count = int(element_count_str) if element_count_str else 0
            else:
                print("ไม่พบข้อมูลจำนวนคอมเม้น")
        except Exception as e:
            print("ไม่สามารถดึงข้อมูลจากโพสต์:")

        post_two = []
        # ตรวจสอบว่า len(comments) มากกว่าค่าที่ต้องการหรือไม่
        if len(comments) > comments_count:
            # ใช้ deque เพื่อเลือกจำนวนคอมเมนต์จากท้ายสุด
            selected = deque(comments, maxlen=comments_count)
            # ตรวจสอบว่า deque มีข้อมูลเก่าออกไปหรือไม่
            if len(selected) < len(comments):
                # ถ้า deque มีข้อมูลเก่า เราก็จะเก็บข้อมูลที่ถูกลบออก
                while len(comments) > len(selected):
                    post_two.append(comments.pop(0))  # ลบข้อมูลที่เก่าออกจาก list comments
            # แปลง deque เป็น list
            selected_comments = list(selected)
        else:
            selected_comments = comments  # ถ้าความยาวไม่มากกว่าที่คาดไว้ ให้ใช้ comments ทั้งหมด

        # 🔹 บันทึกข้อมูลโพสต์ post_url
        # posts_data.append({
        #     "group_url": group_url,
        #     "post_id": post_id,
        #     "post_url": post_url,
        #     "user": poster_name,
        #     "post_text": post_text,
        #     "post_two": post_two,
        #     "like_count": share_count,
        #     "image_urls": image_urls,
        #     "selected_comments": selected_comments,
        #     "comments_count": comments_count,
        #     "like_count": like_count,
        #     "share_count": share_count
        # })
        print("comments: ", comments)
        print("selected_comments: ", selected_comments)
        print("comments_count: ", comments_count)
        print("like_count: ", like_count)
        print("share_count: ", share_count)
        post_instance = FacebookGroup.objects(group_url = group_url,post_id = post_id).first()
        if post_instance:
            # อัปเดตโพสต์ที่มีอยู่
            post_instance.update(
                set__post_url = post_id,
                set__user = poster_name,
                set__post_text = post_text,
                set__post_two = str(post_two) if post_two is not None else "",
                set__image_urls = image_urls,
                set__comments = selected_comments,
                set__comments_count = comments_count,
                set__like_count = like_count,
                set__share_count = share_count,
                set__updated_at = datetime.datetime.utcnow()
            )
            print(f"อัปเดตโพสต์สำเร็จ: {post_url}")
        else:
            # สร้างโพสต์ใหม่
            new_post = FacebookGroup(
                post_id = post_id,
                group_url = group_url,
                post_url = post_url,
                user = poster_name,
                post_text = post_text,
                post_two = str(post_two) if post_two is not None else "",
                image_urls = image_urls,
                comments = selected_comments,
                comments_count = comments_count,
                like_count = like_count,
                share_count = share_count
            )
            new_post.save()
            print(f"เพิ่มโพสต์ใหม่สำเร็จ: {post_url}")

# 🔹 ปิดเบราว์เซอร์
time.sleep(2)  # เพิ่มเวลาเล็กน้อยเพื่อให้แน่ใจว่าเบราว์เซอร์ได้โหลดข้อมูลก่อนปิด
driver.quit()

# for post in posts_data:
#     post_instance = FacebookGroup.objects(group_url=post['group_url'],post_id=post['post_id']).first()

#     if post_instance:
#         # อัปเดตโพสต์ที่มีอยู่
#         post_instance.update(
#             set__post_url=post['post_url'],
#             set__user=post['user'],
#             set__post_text=post['post_text'],
#             set__post_two=str(post['post_two']) if post['post_two'] is not None else "",
#             set__image_urls=post['image_urls'],
#             set__comments=post['selected_comments'],
#             set__comments_count=post['comments_count'],
#             set__like_count=post['like_count'],
#             set__share_count=post['share_count'],
#             set__updated_at=datetime.datetime.utcnow()
#         )
#         print(f"อัปเดตโพสต์สำเร็จ: {post['post_url']}")
#     else:
#         # สร้างโพสต์ใหม่
#         new_post = FacebookGroup(
#             post_id=post['post_id'],
#             group_url=post['group_url'],
#             post_url=post['post_url'],
#             user=post['user'],
#             post_text=post['post_text'],
#             post_two=str(post['post_two']) if post['post_two'] is not None else "",
#             image_urls=post['image_urls'],
#             comments=post['selected_comments'],
#             comments_count=post['comments_count'],
#             like_count=post['like_count'],
#             share_count=post['share_count']
#         )
#         new_post.save()
#         print(f"เพิ่มโพสต์ใหม่สำเร็จ: {post['post_url']}")

#     print(f"📌 ชื่อผู้โพสต์: {post['post_url']}")
#     print(f"👤 ชื่อผู้โพสต์: {post['user']}")
#     print(f"📜 ข้อความโพสต์: {post['post_text']}")
#     print(f"📜📜 โพสต์2: {post['post_two']}")
#     print(f"📷 รูปภาพทั้งหมด: {post['image_urls']}")
#     print(f"\n🔹 คอมเมนต์: {post['selected_comments']}")
#     print(f"📊 จำนวนคอมเมนต์: {post['comments_count']}")
#     print(f"👍 ยอดไลค์: {post['like_count']}")
#     print(f"🔁 ยอดแชร์: {post['share_count']}")
#     print("\n🎉 ดึงข้อมูลสำเร็จ!")