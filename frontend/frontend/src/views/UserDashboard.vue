<template>
  <div class="user-container">
    <!-- 顶部导航栏 -->
    <el-header class="header">
      <div class="header-left">
        <h2>🎓 物品柜管理系统 - 用户面板</h2>
      </div>
      <div class="header-right">
        <el-badge :value="unreadCount" :max="99" class="message-badge">
          <el-button @click="showMessages = true">
            <el-icon><Bell /></el-icon>
            消息
          </el-button>
        </el-badge>
        <span>欢迎，{{ userInfo.username }}</span>
        <el-button type="danger" size="small" @click="handleLogout">退出登录</el-button>
      </div>
    </el-header>

    <!-- 主内容区 -->
    <el-container class="main-container">
      <el-main class="content">
        <h3>我的物品</h3>
        
        <el-table :data="userItems" style="width: 100%" v-loading="loading">
          <el-table-column prop="name" label="物品名称" />
          <el-table-column label="柜子编号">
            <template #default="{ row }">
              {{ getLockerCode(row.locker_id) }}
            </template>
          </el-table-column>
          <el-table-column prop="stored_at" label="存入时间" />
          <el-table-column label="滞留状态">
            <template #default="{ row }">
              <el-tag 
                :type="isOverdue(row) ? 'danger' : 'success'"
                :style="{ backgroundColor: isOverdue(row) ? '#fff5f5' : '' }"
              >
                {{ isOverdue(row) ? '滞留' : '正常' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作">
            <template #default="{ row }">
              <el-button 
                type="primary" 
                size="small" 
                @click="handleRetrieve(row.id)"
                :disabled="isOverdue(row)"
              >
                取出
              </el-button>
            </template>
          </el-table-column>
        </el-table>

        <div v-if="userItems.length === 0" class="empty-state">
          <el-empty description="暂无物品" />
        </div>
      </el-main>
    </el-container>

    <!-- 消息对话框 -->
    <el-dialog v-model="showMessages" title="我的消息" width="600px" @open="loadMessages">
      <el-table :data="messages" style="width: 100%">
        <el-table-column prop="title" label="标题" width="120" />
        <el-table-column prop="content" label="内容" />
        <el-table-column prop="sent_at" label="发送时间" width="160" />
        <el-table-column label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.is_read ? 'success' : 'warning'">
              {{ row.is_read ? '已读' : '未读' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="80">
          <template #default="{ row }">
            <el-button 
              v-if="!row.is_read" 
              type="text" 
              size="small" 
              @click="markAsRead(row.id)"
            >
              标记已读
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <template #footer>
        <el-button @click="showMessages = false">关闭</el-button>
        <el-button type="primary" @click="markAllAsRead">全部标记已读</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { Bell } from '@element-plus/icons-vue'
import { 
  getUserItems, 
  retrieveItem, 
  getUserMessages, 
  markMessageRead, 
  getUnreadMessageCount 
} from '../api'
import { ElMessage, ElMessageBox } from 'element-plus'

const router = useRouter()
const userInfo = JSON.parse(localStorage.getItem('userInfo') || '{}')

// 数据
const userItems = ref([])
const messages = ref([])
const unreadCount = ref(0)
const showMessages = ref(false)
const loading = ref(false)

// 计算属性
const lockers = ref([])

// 获取柜子编号
const getLockerCode = (lockerId) => {
  const locker = lockers.value.find(l => l.id === lockerId)
  return locker ? locker.code : '未知'
}

// 检查是否滞留（超过72小时）
const isOverdue = (item) => {
  const storedTime = new Date(item.stored_at).getTime()
  const currentTime = new Date().getTime()
  const hoursDiff = (currentTime - storedTime) / (1000 * 60 * 60)
  return hoursDiff > 72
}

// 加载数据
const loadData = async () => {
  try {
    loading.value = true
    
    // 获取用户物品
    const itemsRes = await getUserItems(userInfo.user_id)
    userItems.value = itemsRes.data
    
    // 获取柜子信息用于显示柜子编号
    const lockersRes = await fetch('http://localhost:8001/lockers')
    lockers.value = await lockersRes.json()
    
    // 获取未读消息数量
    const countRes = await getUnreadMessageCount(userInfo.user_id)
    unreadCount.value = countRes.data.unread_count
    
  } catch (error) {
    ElMessage.error('数据加载失败')
  } finally {
    loading.value = false
  }
}

// 加载消息
const loadMessages = async () => {
  try {
    const res = await getUserMessages(userInfo.user_id)
    messages.value = res.data
  } catch (error) {
    ElMessage.error('消息加载失败')
  }
}

// 取出物品
const handleRetrieve = async (itemId) => {
  try {
    await ElMessageBox.confirm('确定要取出该物品吗？', '确认操作', {
      type: 'warning'
    })
    
    await retrieveItem(itemId)
    ElMessage.success('物品取出成功')
    loadData()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('取出失败')
    }
  }
}

// 标记消息为已读
const markAsRead = async (messageId) => {
  try {
    await markMessageRead(messageId)
    ElMessage.success('消息已标记为已读')
    loadMessages()
    loadData() // 刷新未读数量
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

// 全部标记为已读
const markAllAsRead = async () => {
  try {
    const unreadMessages = messages.value.filter(m => !m.is_read)
    for (const message of unreadMessages) {
      await markMessageRead(message.id)
    }
    ElMessage.success('所有消息已标记为已读')
    loadMessages()
    loadData() // 刷新未读数量
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

// 退出登录
const handleLogout = () => {
  localStorage.removeItem('token')
  localStorage.removeItem('userInfo')
  router.push('/login')
}

onMounted(() => {
  loadData()
  
  // 定时刷新数据（每30秒）
  setInterval(() => {
    loadData()
  }, 30000)
})
</script>

<style scoped>
.user-container {
  height: 100vh;
  display: flex;
  flex-direction: column;
}

.header {
  background-color: #67c23a;
  color: white;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 20px;
}

.header h2 {
  margin: 0;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 15px;
}

.message-badge {
  margin-right: 10px;
}

.main-container {
  flex: 1;
  overflow: hidden;
}

.content {
  padding: 20px;
  overflow-y: auto;
}

.empty-state {
  text-align: center;
  margin-top: 50px;
}

:deep(.el-table .cell) {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

:deep(.el-table .el-tag) {
  border: none;
  font-weight: bold;
}
</style>