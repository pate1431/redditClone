import { useUser } from "./UserContext";

export function UserSwitcher() {
  const { userId, setUserId } = useUser();
  return (
    <select value={userId} onChange={(e) => setUserId(Number(e.target.value))}>
      <option value={1}>Sneh</option>
      <option value={2}>Kimii</option>
      <option value={3}>Lucia</option>
    </select>
  );
}
