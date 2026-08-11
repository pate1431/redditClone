from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class PostCreate(BaseModel):
    title: str
    body: Optional[str] = None
    user_id: int

class CommentCreate(BaseModel):
    body: str
    user_id: int

class VoteCreate(BaseModel):
    user_id: int
    value: int # +1 or -1

class PostOut(BaseModel):
    id: int
    title: str
    body: Optional[str]
    created_at: datetime
    comments_count: int
    vote_score: int

    class Config:
        from_attributes = True

class CommentOut(BaseModel):
    id:int
    body: str
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True