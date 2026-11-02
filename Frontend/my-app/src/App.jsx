import Home from "./pages/Home"
import Login from "./auth/Login"
import Signup from "./auth/Signup"
import { Routes, Route, Link } from 'react-router-dom'

  function App() {

    return (
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/Signup" element={<Signup />} />
        <Route path="/Login" element={<Login />} />

      </Routes>
    )
  }

export default App
