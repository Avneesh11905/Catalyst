import { Route, Routes } from 'react-router-dom'
import './App.css'
import Home from './pages/home'
import Login from './pages/login'
import Register from './pages/register'
import OtpPage from './pages/otp'
import { IsLoggedIn, NotRequireAuth } from './components/is-logged-in'
import { PersistentLogin , RequireAuth} from './components/persistent-login'

function App() {
  return (  
    <Routes>
      <Route element={<PersistentLogin />} >
        <Route element={<RequireAuth />}>
          <Route path="/" element={<Home/>} />
        </Route>
      </Route>
      <Route element={<IsLoggedIn/>}> 
        <Route element={<NotRequireAuth />}>
          <Route path="/login" element={<Login/>} />
          <Route path='/register' element={<Register/>}/>
          <Route path='/otp' element={<OtpPage/>}/>
        </Route>
      </Route>
    </Routes>
  )
}

export default App
