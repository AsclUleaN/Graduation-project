import { createRouter, createWebHashHistory } from 'vue-router'
import Login from './views/Login.vue'
import Register from './views/Register.vue'
import AdminDashboard from './views/AdminDashboard.vue'
import UserDashboard from './views/UserDashboard.vue'

const routes = [
  { path: '/', redirect: '/login' },
  { path: '/login', component: Login },
  { path: '/register', component: Register },
  { path: '/admin', component: AdminDashboard },
  { path: '/user', component: UserDashboard }
]

const router = createRouter({
  history: createWebHashHistory(),
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  const userInfo = JSON.parse(localStorage.getItem('userInfo') || '{}')
  
  // 如果访问登录或注册页面且已登录，重定向到对应主页
  if ((to.path === '/login' || to.path === '/register') && token) {
    if (userInfo.user_type === 'admin') {
      next('/admin')
    } else {
      next('/user')
    }
    return
  }
  
  // 如果访问需要认证的页面但未登录，重定向到登录页
  if ((to.path === '/admin' || to.path === '/user') && !token) {
    next('/login')
    return
  }
  
  // 检查权限
  if (to.path === '/admin' && userInfo.user_type !== 'admin') {
    next('/user')
    return
  }
  
  if (to.path === '/user' && userInfo.user_type === 'admin') {
    next('/admin')
    return
  }
  
  next()
})

export default router