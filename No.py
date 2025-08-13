import datetime
from mongoengine import connect, Document, StringField, IntField, DateTimeField

# เชื่อมต่อกับฐานข้อมูล MongoDB
connect('webScraping', host='10.100.100.28', port=27017)

# สร้างโมเดลสำหรับ Facebook Group
class FacebookGroup(Document):
    postIndex = IntField(required=True)  # รหัสโพสต์
    user = StringField()    # ชื่อผู้โพสต์
    comment = StringField() # ข้อความความคิดเห็น
    img = StringField()     # URL ของรูปภาพ
    totalLikes = IntField() # จำนวนไลค์
    totalShare = IntField() # จำนวนแชร์
    totalComment = IntField() # จำนวนความคิดเห็น
    created_at = DateTimeField(default=datetime.datetime.utcnow)  # วันที่และเวลาที่สร้างโพสต์
    updated_at = DateTimeField(default=datetime.datetime.utcnow)  # วันที่และเวลาที่อัปเดตโพสต์

# เพิ่มข้อมูลใหม่
new_post = FacebookGroup(
    postIndex=1,
    user="John Doe",
    comment="This is a great post!",
    img="http://example.com/image.jpg",
    totalLikes=150,
    totalShare=50,
    totalComment=30
)

# บันทึกข้อมูลลงในฐานข้อมูล
new_post.save()

# ดึงข้อมูลทั้งหมดจาก FacebookGroup
all_posts = FacebookGroup.objects()

# แสดงข้อมูลที่ดึงมา
for post in all_posts:
    print(f"Post Index: {post.postIndex}, User: {post.user}, Comment: {post.comment}, Image: {post.img}, Likes: {post.totalLikes}, Shares: {post.totalShare}, Comments: {post.totalComment}, Created At: {post.created_at}, Updated At: {post.updated_at}")
