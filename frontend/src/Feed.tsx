import { useEffect, useState } from "react";
import { getPosts, votePost } from "./api";
import type { Post } from "./api";
import { useUser } from "./UserContext";
import { Link } from "react-router-dom";

export function Feed() {
  const [posts, setPosts] = useState<Post[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const { userId } = useUser();

  useEffect(() => {
    getPosts()
      .then(setPosts)
      .catch(() => setError("Failed to load posts"))
      .finally(() => setLoading(false));
  }, []);

  async function handleVote(postId: number, value: number) {
    try {
      const result = await votePost(postId, userId, value);
      setPosts((prev) =>
        prev.map((p) =>
          p.id === postId ? { ...p, vote_score: result.vote_score } : p,
        ),
      );
    } catch {
      setError("Failed to vote - refresh to see the real state");
    }
  }

  if (loading) return <p>Loading...</p>;
  if (error) return <p>{error}</p>;

  return (
    <div>
      {posts.map((post) => (
        <div
          key={post.id}
          style={{ border: "1px solid #ccc", padding: 8, marginBottom: 8 }}
        >
          <button onClick={() => handleVote(post.id, 1)}>▲</button>
          <span> {post.vote_score}</span>
          <button onClick={() => handleVote(post.id, -1)}>▼</button>
          <Link to={`/posts/${post.id}`}>
            <strong>{post.title}</strong>
          </Link>
          <p>{post.comment_count} comments</p>
        </div>
      ))}
    </div>
  );
}
