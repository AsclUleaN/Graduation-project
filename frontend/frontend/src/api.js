import axios from 'axios'

const api = axios.create({
  baseURL: 'http://localhost:8001',
  timeout: 10000
})

// 请求拦截器，自动添加token
api.interceptors.request.use(config => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// 响应拦截器，处理token过期
api.interceptors.response.use(
  response => response,
  error => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('userInfo')
      window.location.href = '/#/login'
    }
    return Promise.reject(error)
  }
)

// 用户认证相关
const register = (data) => api.post('/register', data)
const login = (data) => api.post('/login', data)

// 用户管理相关
const getPendingUsers = () => api.get('/users/pending')
const getAllUsers = () => api.get('/users')
const updateUserStatus = (userId, status) => api.put(`/users/${userId}/status`, { status })
const importUsersCSV = (file) => {
  const formData = new FormData()
  formData.append('file', file)
  return api.post('/users/import-csv', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
}

// 柜子管理相关
const getLockers = () => api.get('/lockers')

// 物品管理相关
const storeItem = (data) => api.post('/items', data)
const getUserItems = (userId) => api.get(`/items/user/${userId}`)
const retrieveItem = (itemId) => api.post(`/items/${itemId}/retrieve`)
const forceRetrieveItem = (itemId) => api.post(`/items/${itemId}/force-retrieve`)
const importItemsCSV = (file) => {
  const formData = new FormData()
  formData.append('file', file)
  return api.post('/items/import-csv', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
}

// 消息管理相关
const getUserMessages = (userId) => api.get(`/messages/user/${userId}`)
const markMessageRead = (messageId) => api.put(`/messages/${messageId}/read`)
const getUnreadMessageCount = (userId) => api.get(`/messages/user/${userId}/unread-count`)

// 滞留物品管理相关
const getOverdueItems = () => api.get('/items/overdue')
const sendOverdueReminder = (itemId) => api.post(`/items/${itemId}/send-reminder`)

// 物品管理相关
const getAllItems = () => api.get('/items/all')

export {
  register,
  login,
  getPendingUsers,
  getAllUsers,
  updateUserStatus,
  importUsersCSV,
  getLockers,
  storeItem,
  getUserItems,
  retrieveItem,
  forceRetrieveItem,
  importItemsCSV,
  getUserMessages,
  markMessageRead,
  getUnreadMessageCount,
  getOverdueItems,
  sendOverdueReminder,
  getAllItems
}
