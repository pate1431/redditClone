const BASE_URL = "http://localhost:8000";

export interface Post {
  id: number;
  title: string;
  body: string | null;
  user_id: number;
  created_at: string;
  comment_count: number;
  vote_score: number;
}

export interface Comment {
  id: number;
  body: string;
  user_id: number;
  created_at: string;
}

export async function getPosts(): Promise<Post[]> {
  const res = await fetch(`${BASE_URL}/posts`);
  if (!res.ok) throw new Error("Failed to fetch posts");
  return res.json();
}

export async function getPost(postId: number): Promise<Post> {
  const res = await fetch(`${BASE_URL}/posts/${postId}`);
  if (!res.ok) throw new Error("Failed to fetch post");
  return res.json();
}

export async function getComments(postId: number): Promise<Comment[]> {
  const res = await fetch(`${BASE_URL}/posts/${postId}/comments`);
  if (!res.ok) throw new Error("Failed to fetch comments");
  return res.json();
}

export async function createPost(
  title: string,
  body: string,
  userId: number,
): Promise<Post> {
  const res = await fetch(`${BASE_URL}/posts/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ title, body, user_id: userId }),
  });
  if (!res.ok) throw new Error("Failed to create post");
  return res.json();
}
export async function addComment(
  postId: number,
  body: string,
  userId: number,
): Promise<Comment> {
  const res = await fetch(`${BASE_URL}/posts/${postId}/comments`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ body, user_id: userId }),
  });
  if (!res.ok) throw new Error("Failed to add comment");
  return res.json();
}
export async function votePost(postID: number, userID: number, value: number) {
  const res = await fetch(`${BASE_URL}/posts/${postID}/vote`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ user_id: userID, value }),
  });
  if (!res.ok) throw new Error("Failed to vote on post");
  return res.json();
}
