import { useEffect, useRef, useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import AuthModal from './AuthModal.jsx'
import { AuthAPI } from '../api'
import avatarDefault from '../assets/avatar-default.png'

export default function Header(){
  const nav=useNavigate(); const loc=useLocation()
  const [authOpen,setAuthOpen]=useState(false)
  const [user,setUser]=useState(()=>{ const u=localStorage.getItem('user'); return u?JSON.parse(u):null })
  const redirectRef=useRef(null)

  useEffect(()=>{ const need=loc.state && loc.state.redirectTo; const authed=!!localStorage.getItem('access'); if(need && !authed){ redirectRef.current=loc.state.redirectTo; setAuthOpen(true); nav('.',{replace:true,state:null}) } },[loc.state,nav])
  useEffect(()=>{ const t=localStorage.getItem('access'); if(t && !user){ AuthAPI.me().then(u=>setUser(u)).catch(()=>{}) } },[])
  useEffect(()=>{ const h=e=>setUser(e.detail); window.addEventListener('user:update',h); return ()=>window.removeEventListener('user:update',h) },[])
  const logout=()=>{ AuthAPI.logout(); setUser(null); if(loc.pathname.startsWith('/profile')) nav('/',{replace:true}) }
  const label = (user?.username?.trim()) || user?.email || 'Профиль'
  const avatarSrc = user?.avatar_url || avatarDefault

  const onAuthSuccess=(u)=>{ setUser(u); const to=redirectRef.current; redirectRef.current=null; if(to) nav(to,{replace:true}); setAuthOpen(false) }

  return (
    <header className="site-header">
      <div className="container header-inner">
        <a className="logo-wrap" href="/#/" onClick={(e)=>{e.preventDefault(); nav('/') }}><span className="logo-dot"/> Кабинет</a>
        <nav className="nav">
          <Link to="/">Главная</Link>
          {user && <Link to="/profile">Профиль</Link>}
          <Link to="/terms">Условия</Link>
          <Link to="/privacy">Политика</Link>
        </nav>
        <div className="actions">
          {!user ? <button className="link-btn" onClick={()=>setAuthOpen(true)}>Вход</button> : (
            <div className="user-box">
              <button className="user-chip" onClick={()=>nav('/profile')}>
                <div className="chip-avatar"><img alt="" src={avatarSrc}/></div>
                <div className="chip-label">{label}</div>
              </button>
              <button className="link-btn" onClick={logout}>Выход</button>
            </div>
          )}
        </div>
      </div>
      <AuthModal open={authOpen} onClose={()=>setAuthOpen(false)} onSuccess={onAuthSuccess}/>
    </header>
  )
}