from database import SessionLocal
from models import User, Post, Comment, Vote


db = SessionLocal()

u1 = User(username="Snehal")
u2 = User(username="Krima")
u3 = User(username="lulu chu")
db.add_all([u1, u2, u3])
db.commit()

p1 = Post(title="First Post", body="I love Krima", user_id=u1.id)
p2 = Post(title="Second Post", body="I love you Snehal", user_id=u2.id)
db.add_all([p1, p2])
db.commit()

c1 = Comment(body="I love this couple", post_id=p2.id, user_id=u3.id)
c3 = Comment(body="I love this couple", post_id=p1.id, user_id=u3.id)
db.add_all([c1, c3])
db.commit()

v1 = Vote(user_id=u1.id, post_id=p2.id, value=1)
v2 = Vote(user_id=u2.id, post_id=p1.id, value=1)
db.add_all([v1, v2])
db.commit()

print("Database seeded successfully.")