import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { getPost, getComments, addComment } from "./api";
import type { Post, Comment } from "./api";
import { useUser } from "./UserContext";

export function PostDetail() {
  const { id } = useParams();
  const postId = Number(id);
  const [post, setPost] = useState<Post | null>(null);
  const [comments, setComments] = useState<Comment[]>([]);
  const [newComment, setNewComment] = useState("");
  const { userId } = useUser();

  useEffect(() => {
    getPost(postId).then(setPost);
    getComments(postId).then(setComments);
  }, [postId]);

  async function handleAddComment() {
    if (!newComment.trim()) return;
    const comment = await addComment(postId, newComment, userId);
    setComments((prev) => [...prev, comment]);
    setNewComment("");
  }

  if (!post) return <p>Loading</p>;

  return (
    <div>
      <h2>{post.title}</h2>
      <p>{post.body}</p>
      <h4>Comments</h4>
      {comments.map((c) => (
        <p key={c.id}> {c.body}</p>
      ))}
      <input
        value={newComment}
        onChange={(e) => setNewComment(e.target.value)}
      />
      <button onClick={handleAddComment}>Add Comment</button>
    </div>
  );
}
