from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from sqlalchemy import func
from models import Post, Comment, Vote
from schemas import PostCreate, CommentCreate, VoteCreate, PostOut, CommentOut

router = APIRouter(prefix="/posts", tags=["Posts"])

@router.get("/", response_model=list[PostOut])
def list_posts(skip: int =0, limit: int =20, db:Session = Depends(get_db)):
    results = (
        db.query(
            Post,
            func.count(Comment.id).label("comments_count"),
            func.coalesce(func.sum(Vote.value), 0).label("vote_score"),
        )
        .outerjoin(Comment, Comment.post_id == Post.id)
        .outerjoin(Vote, Vote.post_id == Post.id)
        .group_by(Post.id)
        .offset(skip)
        .limit(limit)
        .all()
    )
    return [
        PostOut(**post.__dict__, comments_count=cc, vote_score=vs)
        for post, cc, vs in results
    ]
@router.post("/", response_model=PostOut)
def create_post(payload: PostCreate, db: Session = Depends(get_db)):
    post = Post(**payload.dict())
    db.add(post)
    db.commit()
    db.refresh(post)
    return PostOut(**post.__dict__, comments_count=0, vote_score=0)
@router.get("/{post_id}", response_model=PostOut)
def get_post(post_id: int, db: Session = Depends(get_db)):
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    comments_count = db.query(Comment).filter(Comment.post_id == post_id).count()
    vote_score = db.query(func.coalesce(func.sum(Vote.value), 0)).filter(Vote.post_id == post_id).scalar()
    return PostOut(**post.__dict__, comments_count=comments_count, vote_score=vote_score)

@router.get("/{post_id}/comments", response_model=list[CommentOut])
def get_comments(post_id: int, db: Session = Depends(get_db)):
    return db.query(Comment).filter(Comment.post_id == post_id).all()

@router.post("/{post_id}/comments", response_model=CommentOut)
def add_comment(post_id: int, payload: CommentCreate, db: Session = Depends(get_db)):
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    comment = Comment(post_id=post_id, **payload.dict())
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment

@router.post("/{post_id}/vote")
def vote_post(post_id: int, payload: VoteCreate, db: Session = Depends(get_db)):
    existing = (
        db.query(Vote)
        .filter(Vote.post_id == post_id, Vote.user_id == payload.user_id)
        .first()
    )
    if existing:
        if existing.value == payload.value:
            db.delete(existing)
            db.commit()
            return {"status": "removed"}
        else:
            existing.value = payload.value
            db.commit()
            return {"status": "flipped"}
    vote = Vote(post_id=post_id, **payload.dict())
    db.add(vote)
    db.commit()
    return{"status": "added"}