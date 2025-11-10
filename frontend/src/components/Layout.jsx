import Header from './Header.jsx'
import ToastHost from './Toast.jsx'
import { Outlet } from 'react-router-dom'
export default function Layout(){
  return (
    <div className="layout">
      <Header/>
      <main className="page"><Outlet/></main>
      <footer className="site-footer"><div className="container">© {new Date().getFullYear()} Кабинет</div></footer>
      <ToastHost/>
    </div>
  )
}