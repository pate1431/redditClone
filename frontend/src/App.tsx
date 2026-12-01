import { BrowserRouter, Routes, Route } from "react-router-dom";
import { UserProvider } from "./UserContext";
import { UserSwitcher } from "./UserSwitcher";
import { Feed } from "./Feed";
import { PostDetail } from "./PostDetail";

function App() {
  return (
    <UserProvider>
      <BrowserRouter>
        <UserSwitcher />
        <Routes>
          <Route path="/" element={<Feed />} />
          <Route path="/posts/:id" element={<PostDetail />} />
        </Routes>
      </BrowserRouter>
    </UserProvider>
  );
}

export default App;
