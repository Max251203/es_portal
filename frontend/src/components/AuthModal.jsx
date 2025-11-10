import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { AuthAPI } from '../api'
import { toast } from './Toast.jsx'

const emailRx=/^[^\s@]+@[^\s@]+\.[^\s@]+$/
function PasswordField({value,onChange,placeholder,id}){
  const [show,setShow]=useState(false)
  return (
    <div className="input-wrap pw-wrap">
      <input id={id} type={show?'text':'password'} placeholder={placeholder} value={value} onChange={onChange}/>
      <button type="button" className="pw-toggle" onClick={()=>setShow(s=>!s)}>{show?'🙈':'👁️'}</button>
    </div>
  )
}

export default function AuthModal({open,onClose,onSuccess}){
  const [mode,setMode]=useState('login')
  const [loading,setLoading]=useState(false)
  const [error,setError]=useState('')
  const [ok,setOk]=useState(false)

  const [idn,setIdn]=useState(''); const [pwd,setPwd]=useState('')
  const [email,setEmail]=useState(''); const [username,setUsername]=useState('')
  const [rpwd,setRpwd]=useState(''); const [avatar,setAvatar]=useState(null)
  const fileRef=useRef(null)

  useEffect(()=>{ if(!open){ setMode('login'); setError(''); setIdn(''); setPwd(''); setEmail(''); setUsername(''); setRpwd(''); setAvatar(null); if(fileRef.current) fileRef.current.value='' } },[open])

  const canLogin = idn.trim().length>0 && pwd.trim().length>=1 && !loading
  const canRegister = ok && emailRx.test(email.trim()) && !loading

  const submitLogin=async()=>{
    if(!canLogin) return
    try{ setLoading(true); setError(''); const u=await AuthAPI.login(idn.trim(),pwd); window.dispatchEvent(new CustomEvent('user:update',{detail:u})); onSuccess?.(u); onClose?.() }
    catch(e){ setError(e.message) } finally{ setLoading(false) }
  }

  const onPickAvatar=(e)=>{ const f=e.target.files?.[0]||null; setAvatar(f) }
  const submitRegister=async()=>{
    if(!canRegister){ if(!ok) setError('Подтвердите условия'); else if(!emailRx.test(email.trim())) setError('Введите корректный e‑mail'); return }
    try{
      setLoading(true); setError('')
      await AuthAPI.registerRequest({email:email.trim(), username:username.trim(), avatar})
      toast('Заявка отправлена. Ожидайте подтверждения.','success'); onClose?.()
    }catch(e){ setError(e.message) } finally{ setLoading(false) }
  }

  if(!open) return null
  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal auth-modal" onClick={e=>e.stopPropagation()}>
        <button className="modal-x" onClick={onClose}>×</button>
        <h3 className="modal-title">{mode==='login'?'Вход':'Регистрация'}</h3>

        {mode==='login'?(
          <>
            <div className="form-row"><input placeholder="Логин или e‑mail" value={idn} onChange={e=>setIdn(e.target.value)} /></div>
            <div className="form-row"><PasswordField id="login-pass" placeholder="Пароль" value={pwd} onChange={e=>setPwd(e.target.value)} /></div>
            {error && <div className="form-row form-error">{error}</div>}
            <div className="form-row two">
              <button className={`btn ${loading?'loading':''}`} disabled={!canLogin} onClick={submitLogin}><span className="spinner" /> <span className="label">Войти</span></button>
              <button className="link-btn" onClick={()=>{setMode('register'); setError('')}}>Нет аккаунта? → Регистрация</button>
            </div>
          </>
        ):(
          <>
            <div className="avatar-uploader hint" onClick={()=>fileRef.current?.click()}>
              {avatar? <img alt="" src={URL.createObjectURL(avatar)} /> : <div className="avatar-placeholder"><span>Добавить фото</span></div>}
              <input ref={fileRef} id="reg-avatar" type="file" accept="image/*" hidden onChange={onPickAvatar}/>
            </div>
            <div className="form-row"><input placeholder="E‑mail" value={email} onChange={e=>setEmail(e.target.value)} /></div>
            <div className="form-row"><input placeholder="Логин (необязательно)" value={username} onChange={e=>setUsername(e.target.value)} /></div>
            <div className="form-row agree">
              <label className="agree-line">
                <input type="checkbox" checked={ok} onChange={e=>setOk(e.target.checked)} />
                <span>Принимаю <Link to="/terms" onClick={onClose}>Соглашение</Link> и <Link to="/privacy" onClick={onClose}>Политику</Link></span>
              </label>
            </div>
            {error && <div className="form-row form-error">{error}</div>}
            <div className="form-row two">
              <button className={`btn ${loading?'loading':''}`} disabled={!canRegister} onClick={submitRegister}><span className="spinner"/> <span className="label">Отправить заявку</span></button>
              <button className="link-btn" onClick={()=>{setMode('login'); setError('')}}>Есть аккаунт? → Вход</button>
            </div>
          </>
        )}
      </div>
    </div>
  )
}