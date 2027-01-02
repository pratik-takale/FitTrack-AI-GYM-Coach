import { Outlet } from 'react-router-dom'

import Sidebar from './Sidebar'
import Navbar from './Navbar'


export default function DashboardLayout() {
  return (
    <div className="min-h-screen bg-background text-foreground">

      <Sidebar />

      <div className="min-h-screen min-w-0 lg:ml-64">

        <Navbar />

        <div className="mx-auto max-w-7xl">
          <Outlet />
        </div>

      </div>

    </div>
  )
}