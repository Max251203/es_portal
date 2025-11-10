import { useEffect, useState } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import { AuthAPI } from '../api'

export default function RequireAuth({children}){
  const nav=useNavigate(); const loc=useLocation(); const [checking,setChecking]=useState(true)
  useEffect(()=>{ (async()=>{
    if(localStorage.getItem('access')){ setChecking(false); return }
    if(localStorage.getItem('refresh')){ try{ await AuthAPI.bootstrap() }catch{} }
    if(!localStorage.getItem('access')){ setChecking(false); nav('/',{replace:true,state:{redirectTo:loc.pathname}}) } else setChecking(false)
  })() },[loc.pathname,nav])
  useEffect(()=>{ const on=e=>{ if(!e.detail) nav('/',{replace:true}) }; window.addEventListener('user:update',on); return ()=>window.removeEventListener('user:update',on) },[nav])
  if(checking) return null
  return children
}