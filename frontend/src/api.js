const API = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api'

function getAccess(){ return localStorage.getItem('access') || '' }
function getRefresh(){ return localStorage.getItem('refresh') || '' }
function emitUser(u){ window.dispatchEvent(new CustomEvent('user:update',{detail:u||null})) }
function parseJsonSafe(t){ try{ return t?JSON.parse(t):{} }catch{ return {} } }
function buildError(text){ const d=parseJsonSafe(text); if(d.detail) return new Error(d.detail); return new Error('Ошибка запроса') }

async function refreshToken(){
  const refresh=getRefresh(); if(!refresh) return null
  const r=await fetch(API+'/auth/token/refresh/',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({refresh})})
  const t=await r.text(); if(!r.ok) return null
  const d=parseJsonSafe(t); if(d.access){ localStorage.setItem('access',d.access); return d.access }
  return null
}

async function request(path, options={}, retried=false){
  const url = path.startsWith('http') ? path : (API + path)
  const res = await fetch(url, options)
  const txt = await res.text()
  if(res.status===401 && !retried && (options.headers?.Authorization)){
    const na = await refreshToken()
    if(na){
      const headers = {...(options.headers||{}), Authorization: `Bearer ${na}`}
      const r2 = await fetch(url, {...options, headers})
      const t2 = await r2.text()
      if(!r2.ok) throw buildError(t2); return parseJsonSafe(t2)
    }else{
      localStorage.removeItem('access'); localStorage.removeItem('refresh'); localStorage.removeItem('user'); emitUser(null)
      throw buildError(txt||'{"detail":"Требуется авторизация"}')
    }
  }
  if(!res.ok) throw buildError(txt)
  return parseJsonSafe(txt)
}

function authed(path, options={}){
  const access=getAccess(); if(!access) return Promise.reject(new Error('Требуется авторизация'))
  const headers = {...(options.headers||{}), Authorization:`Bearer ${access}`}
  return request(path, {...options, headers})
}

export const AuthAPI = {
  async login(identifier, password){
    const d=await request('/auth/login/',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({identifier,password})})
    localStorage.setItem('access',d.access); localStorage.setItem('refresh',d.refresh); localStorage.setItem('user',JSON.stringify(d.user)); emitUser(d.user); return d.user
  },
  async registerRequest({email,username,avatar}){
    const fd=new FormData(); fd.append('email',email); if(username) fd.append('username',username); if(avatar) fd.append('avatar',avatar)
    return request('/auth/register-request/',{method:'POST',body:fd})
  },
  logout(){ localStorage.removeItem('access'); localStorage.removeItem('refresh'); localStorage.removeItem('user'); emitUser(null) },
  me(){ return authed('/auth/me/') },
  async updateProfile(fd){
    const d=await authed('/auth/profile/',{method:'POST',body:fd})
    localStorage.setItem('user',JSON.stringify(d)); emitUser(d); return d
  },
  requestCode(email){ return request('/auth/password/request-code/',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email})}) },
  confirmCode(email,code,new_password){ return request('/auth/password/confirm/',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email,code,new_password})}) },
  changePassword(old_password,new_password){ return authed('/auth/password/change/',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({old_password,new_password})}) },

  // админ
  listUsers(){ return authed('/admin/users/') },
  createUser(fd){ return authed('/admin/users/',{method:'POST',body:fd}) },
  updateUser(id,fd){ return authed(`/admin/users/${id}/`,{method:'PUT',body:fd}) },
  deleteUser(id){ return authed(`/admin/users/${id}/`,{method:'DELETE'}) },

  listRequests(status='pending'){ return authed(`/admin/registration-requests/?status=${encodeURIComponent(status)}`) },
  approveRequest(id, payload={role_code:'user',org_id:null}){ return authed(`/admin/registration-requests/${id}/approve/`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)}) },
  rejectRequest(id){ return authed(`/admin/registration-requests/${id}/reject/`,{method:'POST'}) },

  async bootstrap(){
    const r=getRefresh(); if(!r) return
    if(!getAccess()){ const ok=await refreshToken(); if(!ok) return }
    try{ const me=await this.me(); localStorage.setItem('user',JSON.stringify(me)); emitUser(me) }catch{ this.logout() }
  }
}