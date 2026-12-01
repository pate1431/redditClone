from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime
from typing import Literal, Optional

class PostCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=300)
    body: Optional[str] = None
    user_id: int

class CommentCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    body: str = Field(min_length=1, max_length=10000)
    user_id: int

class VoteCreate(BaseModel):
    user_id: int
    value: Literal[1, -1]

class VoteResult(BaseModel):
    status: Literal["Added", "Removed", "Flipped"]
    vote_score: int

class PostOut(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    id: int
    title: str
    body: Optional[str]
    user_id: int
    created_at: datetime
    comment_count: int
    vote_score: int

class CommentOut(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    
    id:int
    body: str
    user_id: int
    created_at: datetime
