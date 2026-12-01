from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database import get_db
from models import Comment, Post, User, Vote
from schemas import CommentCreate, CommentOut, PostCreate, PostOut, VoteCreate, VoteResult

router = APIRouter(prefix="/posts", tags=["Posts"])


def posts_with_stats(db:Session):
    comment_counts = (
        db.query(Comment.post_id, func.count(Comment.id).label("n"))
        .group_by(Comment.post_id)
        .subquery()
    )
    vote_scores = (
        db.query(Vote.post_id, func.sum(Vote.value).label("score"))
        .filter(Vote.post_id.isnot(None))
        .group_by(Vote.post_id)
        .subquery()
    )
    comment_count = func.coalesce(comment_counts.c.n, 0)
    vote_score = func.coalesce(vote_scores.c.score, 0)

    query = (
        db.query(Post, comment_count.label("comment_count"), vote_score.label("vote_score"))
        .outerjoin(comment_counts, comment_counts.c.post_id == Post.id)
        .outerjoin(vote_scores, vote_scores.c.post_id == Post.id)
    )
    return query, vote_score

def to_post_out(post: Post, comment_count: int, vote_score: int) -> PostOut:
    return PostOut(
        id=post.id,
        title=post.title,
        body=post.body,
        user_id=post.user_id,
        created_at=post.created_at,
        comment_count=comment_count,
        vote_score=vote_score,
    )

def get_post_or_404(db:Session, post_id:int) -> Post:
    post = db.get(Post, post_id)
    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")
    return post

def require_user(db: Session, user_id: int) -> None:
    if db.get(User, user_id) is None:
        raise HTTPException(status_code=400, detail=f"Unknown user_id {user_id}")

def current_score(db: Session, post_id: int) -> int:
    return (
        db.query(func.coalesce(func.sum(Vote.value), 0))
        .filter(Vote.post_id == post_id)
        .scalar()
    )

@router.get("/", response_model=list[PostOut])
def list_posts(sort: Literal["new", "top"] = "new", skip: int = Query(0, ge=0), limit: int =Query(20, ge=1, le=100), db:Session = Depends(get_db)):
    query, vote_score = posts_with_stats(db)
    if sort == "top":
        query = query.order_by(vote_score.desc(), Post.created_at.desc(), Post.id.desc())
    else:
        query = query.order_by(Post.created_at.desc(), Post.id.desc())
    rows = query.offset(skip).limit(limit).all()
    return [to_post_out(*row) for row in rows]

@router.post("/", response_model=PostOut, status_code=201)
def create_post(payload: PostCreate, db: Session = Depends(get_db)):
    require_user(db, payload.user_id)
    post = Post(**payload.model_dump())
    db.add(post)
    db.commit()
    db.refresh(post)
    return to_post_out(post, 0, 0)

@router.get("/{post_id}", response_model=PostOut)
def get_post(post_id: int, db: Session = Depends(get_db)):
    query, _ = posts_with_stats(db)
    row = query.filter(Post.id == post_id).first()
    if row is None:
        raise HTTPException(status_code=404, detail="Post not found")
    return to_post_out(*row)


@router.get("/{post_id}/comments", response_model=list[CommentOut])
def get_comments(post_id: int, db: Session = Depends(get_db)):
    return db.query(Comment).filter(Comment.post_id == post_id).order_by(Comment.created_at, Comment.id).all()

@router.post("/{post_id}/comments", response_model=CommentOut, status_code=201)
def add_comment(post_id: int, payload: CommentCreate, db: Session = Depends(get_db)):
    get_post_or_404(db, post_id)
    require_user(db, payload.user_id)
    comment = Comment(post_id=post_id, **payload.model_dump())
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment

@router.post("/{post_id}/vote", response_model=VoteResult)
def vote_post(post_id: int, payload: VoteCreate, db: Session = Depends(get_db)):
    get_post_or_404(db, post_id)
    require_user(db, payload.user_id)

    existing = (
        db.query(Vote)
        .filter(Vote.post_id == post_id, Vote.user_id == payload.user_id)
        .first()
    )
    if existing is None:
        db.add(Vote(post_id=post_id, user_id=payload.user_id, value=payload.value))
        status = "Added"
    elif existing.value == payload.value:
        db.delete(existing)
        status = "Removed"
    else:
        existing.value = payload.value
        status = "Flipped"

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Vote conflict, try again")

    return VoteResult(status=status, vote_score=current_score(db, post_id))