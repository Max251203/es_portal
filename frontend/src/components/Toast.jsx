import { useEffect, useState } from 'react'
export function toast(message, type='info', timeout=2500){
  window.dispatchEvent(new CustomEvent('toast:show',{detail:{message,type,timeout}}))
}
export default function ToastHost(){
  const [list,setList]=useState([])
  useEffect(()=>{
    const on=e=>{
      const id=Date.now()+Math.random()
      const t={id,...e.detail}; setList(p=>[...p,t])
      setTimeout(()=>setList(p=>p.filter(x=>x.id!==id)), t.timeout||2500)
    }
    window.addEventListener('toast:show',on); return ()=>window.removeEventListener('toast:show',on)
  },[])
  return (
    <div style={{position:'fixed',right:16,bottom:16,zIndex:2000,display:'flex',flexDirection:'column',gap:8}}>
      {list.map(t=>(
        <div key={t.id} style={{background:'#fff',border:'1px solid #eee',borderLeft:`4px solid ${t.type==='error'?'#c33': t.type==='success'?'#2a7':'#888'}`,borderRadius:8,padding:'10px 12px',boxShadow:'0 8px 16px rgba(0,0,0,.08)',minWidth:240}}>
          {t.message}
        </div>
      ))}
    </div>
  )
}