<template>
  <div class="admin-container">
    <!-- 顶部导航栏 -->
    <el-header class="header">
      <div class="header-left">
        <h2>🎓 物品柜管理系统 - 管理员面板</h2>
      </div>
      <div class="header-right">
        <span>欢迎，{{ userInfo.username }}</span>
        <el-button type="danger" size="small" @click="handleLogout">退出登录</el-button>
      </div>
    </el-header>

    <!-- 主内容区 -->
    <el-container class="main-container">
      <!-- 侧边栏 -->
      <el-aside width="200px" class="sidebar">
        <el-menu
          :default-active="activeTab"
          @select="handleMenuSelect"
          class="sidebar-menu"
        >
          <el-menu-item index="lockers">
            <el-icon><Box /></el-icon>
            <span>柜子管理</span>
          </el-menu-item>
          <el-menu-item index="users">
            <el-icon><User /></el-icon>
            <span>用户审批</span>
          </el-menu-item>
          <el-menu-item index="store-item">
            <el-icon><Plus /></el-icon>
            <span>存入物品</span>
          </el-menu-item>
          <el-menu-item index="overdue">
            <el-icon><Clock /></el-icon>
            <span>滞留物品</span>
          </el-menu-item>
          <el-menu-item index="import-users">
            <el-icon><Upload /></el-icon>
            <span>导入用户</span>
          </el-menu-item>
          <el-menu-item index="import-items">
            <el-icon><Box /></el-icon>
            <span>导入物品</span>
          </el-menu-item>
          <el-menu-item index="items">
            <el-icon><Goods /></el-icon>
            <span>物品管理</span>
          </el-menu-item>
        </el-menu>
      </el-aside>

      <!-- 内容区域 -->
      <el-main class="content">
        <!-- 柜子管理 -->
        <div v-if="activeTab === 'lockers'">
          <h3>柜子状态管理</h3>

          <!-- 按大小分组显示柜子 -->
          <el-tabs>
            <el-tab-pane label="小柜子 (S)">
              <el-row :gutter="10" class="locker-grid">
                <el-col :span="4" v-for="locker in smallLockers" :key="locker.id">
                  <el-card shadow="hover" class="locker-card" :class="locker.status">
                    <div class="locker-info">
                      <span class="locker-code">{{ locker.code }}</span>
                      <el-tag :type="locker.status === 'empty' ? 'success' : 'danger'" size="small">
                        {{ locker.status === 'empty' ? '空闲' : '占用' }}
                      </el-tag>
                    </div>
                  </el-card>
                </el-col>
              </el-row>
              <div class="locker-summary">小柜子: {{ smallLockers.filter(l => l.status === 'empty').length }} / {{ smallLockers.length }} 空闲</div>
            </el-tab-pane>

            <el-tab-pane label="中柜子 (M)">
              <el-row :gutter="10" class="locker-grid">
                <el-col :span="4" v-for="locker in mediumLockers" :key="locker.id">
                  <el-card shadow="hover" class="locker-card" :class="locker.status">
                    <div class="locker-info">
                      <span class="locker-code">{{ locker.code }}</span>
                      <el-tag :type="locker.status === 'empty' ? 'success' : 'danger'" size="small">
                        {{ locker.status === 'empty' ? '空闲' : '占用' }}
                      </el-tag>
                    </div>
                  </el-card>
                </el-col>
              </el-row>
              <div class="locker-summary">中柜子: {{ mediumLockers.filter(l => l.status === 'empty').length }} / {{ mediumLockers.length }} 空闲</div>
            </el-tab-pane>

            <el-tab-pane label="大柜子 (L)">
              <el-row :gutter="10" class="locker-grid">
                <el-col :span="4" v-for="locker in largeLockers" :key="locker.id">
                  <el-card shadow="hover" class="locker-card" :class="locker.status">
                    <div class="locker-info">
                      <span class="locker-code">{{ locker.code }}</span>
                      <el-tag :type="locker.status === 'empty' ? 'success' : 'danger'" size="small">
                        {{ locker.status === 'empty' ? '空闲' : '占用' }}
                      </el-tag>
                    </div>
                  </el-card>
                </el-col>
              </el-row>
              <div class="locker-summary">大柜子: {{ largeLockers.filter(l => l.status === 'empty').length }} / {{ largeLockers.length }} 空闲</div>
            </el-tab-pane>
          </el-tabs>
        </div>

        <!-- 用户审批 -->
        <div v-if="activeTab === 'users'">
          <h3>待审批用户</h3>
          <el-table :data="pendingUsers" style="width: 100%">
            <el-table-column prop="username" label="用户名" />
            <el-table-column prop="name" label="姓名" />
            <el-table-column prop="user_id" label="用户编号" />
            <el-table-column prop="phone" label="手机号" />
            <el-table-column prop="created_at" label="注册时间" />
            <el-table-column label="操作">
              <template #default="{ row }">
                <el-button type="success" size="small" @click="approveUser(row.id)">通过</el-button>
                <el-button type="danger" size="small" @click="rejectUser(row.id)">拒绝</el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>

        <!-- 存入物品 -->
        <div v-if="activeTab === 'store-item'">
          <h3>存入物品</h3>
          <el-card>
            <el-form :model="storeForm" label-width="100px">
              <el-form-item label="物品名称">
                <el-input v-model="storeForm.name" placeholder="请输入物品名称" />
              </el-form-item>
              <el-form-item label="物品大小">
                <el-radio-group v-model="storeForm.size">
                  <el-radio label="S">小</el-radio>
                  <el-radio label="M">中</el-radio>
                  <el-radio label="L">大</el-radio>
                </el-radio-group>
              </el-form-item>
              <el-form-item label="柜子分配">
                <el-radio-group v-model="storeForm.allocation_type">
                  <el-radio label="auto">自动分配</el-radio>
                  <el-radio label="manual">手动选择</el-radio>
                </el-radio-group>
              </el-form-item>
              <el-form-item label="选择柜子" v-if="storeForm.allocation_type === 'manual'">
                <el-select v-model="storeForm.locker_id" placeholder="请先选择大小" clearable>
                  <el-option
                    v-for="locker in filteredAvailableLockers"
                    :key="locker.id"
                    :label="`${locker.code} (${locker.size_type}型)`"
                    :value="locker.id"
                  />
                </el-select>
              </el-form-item>
              <el-form-item label="选择用户">
                <el-select v-model="storeForm.user_id" placeholder="请选择用户" filterable>
                  <el-option
                    v-for="user in approvedUsers"
                    :key="user.id"
                    :label="`${user.name} (${user.user_id})`"
                    :value="user.id"
                  />
                </el-select>
              </el-form-item>
              <el-form-item>
                <el-button type="primary" @click="handleStoreItem">存入物品</el-button>
              </el-form-item>
            </el-form>
          </el-card>
        </div>

        <!-- 滞留物品 -->
        <div v-if="activeTab === 'overdue'">
          <h3>滞留物品管理</h3>
          <el-table :data="overdueItems" style="width: 100%">
            <el-table-column prop="item_name" label="物品名称" />
            <el-table-column prop="locker_code" label="柜子编号" />
            <el-table-column prop="user_name" label="用户姓名" />
            <el-table-column prop="stored_at" label="存入时间" />
            <el-table-column prop="overdue_hours" label="滞留时长(小时)" />
            <el-table-column label="操作">
              <template #default="{ row }">
                <el-button type="warning" size="small" @click="sendReminder(row.item_id)">发送提醒</el-button>
                <el-button type="danger" size="small" @click="forceRetrieve(row.item_id)">强制取出</el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>

        <!-- 导入用户 -->
        <div v-if="activeTab === 'import-users'">
          <h3>批量导入用户</h3>
          <el-card>
            <el-space style="margin-bottom: 15px">
              <el-button type="primary" @click="downloadUserTemplate">下载用户导入模板</el-button>
              <el-button type="success" @click="loadAllUsers">查看所有用户</el-button>
            </el-space>

            <el-upload
              class="upload-demo"
              :action="''"
              :show-file-list="false"
              :before-upload="beforeUpload"
              accept=".csv"
            >
              <el-button type="primary">选择用户CSV文件</el-button>
              <template #tip>
                <div class="el-upload__tip">
                  CSV格式：姓名,编号,用户名,密码,手机号（至少包含姓名和编号）<br>
                  示例：姓名=S001, 编号=张三, 用户名=zhangsan, 密码=123456, 手机号=13800001001
                </div>
              </template>
            </el-upload>

            <div v-if="importResult" class="import-result">
              <h4>导入结果：</h4>
              <p>总计：{{ importResult.total }} 条</p>
              <p>成功：{{ importResult.success }} 条</p>
              <p>失败：{{ importResult.failed }} 条</p>

              <div v-if="importResult.failed_rows && importResult.failed_rows.length > 0">
                <h5>失败详情：</h5>
                <ul>
                  <li v-for="(row, index) in importResult.failed_rows" :key="index">
                    第{{ row.row }}行：{{ row.reason }}
                  </li>
                </ul>
              </div>
            </div>

            <!-- 用户列表 -->
            <div v-if="showAllUsers" style="margin-top: 20px">
              <h4>所有用户列表</h4>
              <el-table :data="allUsers" style="width: 100%">
                <el-table-column prop="username" label="用户名" width="120" />
                <el-table-column prop="name" label="姓名" width="100" />
                <el-table-column prop="user_id" label="编号" width="100" />
                <el-table-column prop="phone" label="手机号" width="130" />
                <el-table-column prop="status" label="状态" width="100">
                  <template #default="{ row }">
                    <el-tag :type="row.status === 'approved' ? 'success' : row.status === 'pending' ? 'warning' : 'danger'">
                      {{ row.status === 'approved' ? '已审批' : row.status === 'pending' ? '待审批' : '已拒绝' }}
                    </el-tag>
                  </template>
                </el-table-column>
              </el-table>
            </div>
          </el-card>
        </div>

        <!-- 导入物品 -->
        <div v-if="activeTab === 'import-items'">
          <h3>批量导入物品（自动调度）</h3>
          <el-card>
            <el-space style="margin-bottom: 15px">
              <el-button type="primary" @click="downloadItemTemplate">下载物品导入模板</el-button>
            </el-space>

            <el-alert
              title="物品导入说明"
              type="info"
              :closable="false"
              description="上传CSV文件后，系统将根据物品尺寸自动分配柜子：S尺寸->小柜子, M尺寸->中柜子, L尺寸->大柜子"
              style="margin-bottom: 20px"
            />
            <el-upload
              class="upload-demo"
              :action="''"
              :show-file-list="false"
              :before-upload="beforeItemsUpload"
              accept=".csv"
            >
              <el-button type="primary">选择物品CSV文件</el-button>
              <template #tip>
                <div class="el-upload__tip">
                  CSV格式：物品名称,用户编号,尺寸（S/M/L）<br>
                  示例：包裹123,S001,M
                </div>
              </template>
            </el-upload>

            <div v-if="itemImportResult" class="import-result">
              <h4>导入结果：</h4>
              <p>总计：{{ itemImportResult.total }} 条</p>
              <p>成功：{{ itemImportResult.success }} 条</p>
              <p>失败：{{ itemImportResult.failed }} 条</p>

              <div v-if="itemImportResult.allocated_items && itemImportResult.allocated_items.length > 0">
                <h5>分配详情：</h5>
                <el-table :data="itemImportResult.allocated_items" style="width: 100%; margin-top: 10px">
                  <el-table-column prop="物品名称" label="物品名称" />
                  <el-table-column prop="尺寸" label="尺寸" width="60" />
                  <el-table-column prop="柜子编号" label="柜子编号" width="100" />
                  <el-table-column prop="用户" label="用户" />
                </el-table>
              </div>

              <div v-if="itemImportResult.failed_rows.length > 0">
                <h5>失败详情：</h5>
                <ul>
                  <li v-for="row in itemImportResult.failed_rows" :key="row.row">
                    第{{ row.row }}行：{{ row.reason }}
                  </li>
                </ul>
              </div>
            </div>
          </el-card>
        </div>

        <!-- 物品管理 -->
        <div v-if="activeTab === 'items'">
          <h3>物品管理</h3>
          <el-card>
            <el-space style="margin-bottom: 15px">
              <el-button type="primary" @click="loadAllItems">刷新列表</el-button>
              <el-select v-model="itemFilter.size" placeholder="按尺寸筛选" clearable style="width: 120px">
                <el-option label="全部" value="" />
                <el-option label="小(S)" value="S" />
                <el-option label="中(M)" value="M" />
                <el-option label="大(L)" value="L" />
              </el-select>
              <el-select v-model="itemFilter.status" placeholder="按状态筛选" clearable style="width: 120px">
                <el-option label="全部" value="" />
                <el-option label="存储中" value="stored" />
                <el-option label="已取出" value="retrieved" />
                <el-option label="强制取出" value="forced_retrieved" />
              </el-select>
            </el-space>

            <el-table :data="filteredItems" style="width: 100%" v-loading="itemsLoading">
              <el-table-column prop="name" label="物品名称" width="150" />
              <el-table-column prop="size" label="尺寸" width="80">
                <template #default="{ row }">
                  <el-tag :type="row.size === 'S' ? 'success' : row.size === 'M' ? 'warning' : 'danger'" size="small">
                    {{ row.size }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="locker_code" label="柜子编号" width="100">
                <template #default="{ row }">
                  <el-tag type="info">{{ row.locker_code }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="user_name" label="用户" width="100" />
              <el-table-column prop="stored_at" label="存入时间" width="160" />
              <el-table-column prop="status" label="状态" width="100">
                <template #default="{ row }">
                  <el-tag :type="row.status === 'stored' ? 'success' : 'info'">
                    {{ row.status === 'stored' ? '存储中' : row.status === 'retrieved' ? '已取出' : '强制取出' }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column label="操作" width="150">
                <template #default="{ row }">
                  <el-button
                    v-if="row.status === 'stored'"
                    type="danger"
                    size="small"
                    @click="forceRetrieve(row.item_id)"
                  >
                    强制取出
                  </el-button>
                  <span v-else>-</span>
                </template>
              </el-table-column>
            </el-table>

            <div style="margin-top: 15px; color: #666;">
              共 {{ filteredItems.length }} 条记录
            </div>
          </el-card>
        </div>
      </el-main>
    </el-container>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import {
  Box, User, Plus, Clock, Upload, Goods
} from '@element-plus/icons-vue'
import {
  getLockers,
  getPendingUsers,
  getAllUsers,
  updateUserStatus,
  storeItem,
  getOverdueItems,
  sendOverdueReminder,
  forceRetrieveItem,
  importUsersCSV,
  importItemsCSV,
  getAllItems
} from '../api'
import { ElMessage, ElMessageBox } from 'element-plus'

const router = useRouter()
const activeTab = ref('lockers')
const userInfo = JSON.parse(localStorage.getItem('userInfo') || '{}')

// 数据
const lockers = ref([])
const pendingUsers = ref([])
const allUsers = ref([])
const overdueItems = ref([])
const importResult = ref(null)
const itemImportResult = ref(null)
const showAllUsers = ref(false)
const allItems = ref([])
const itemsLoading = ref(false)
const itemFilter = ref({
  size: '',
  status: ''
})

const storeForm = ref({
  locker_id: '',
  user_id: '',
  name: '',
  size: 'M',
  allocation_type: 'auto'
})

// 计算属性
const smallLockers = computed(() =>
  lockers.value.filter(l => l.size_type === 'S')
)

const mediumLockers = computed(() =>
  lockers.value.filter(l => l.size_type === 'M')
)

const largeLockers = computed(() =>
  lockers.value.filter(l => l.size_type === 'L')
)

const filteredAvailableLockers = computed(() => {
  if (!storeForm.value.size) return lockers.value.filter(l => l.status === 'empty')
  return lockers.value.filter(l => l.size_type === storeForm.value.size && l.status === 'empty')
})

const approvedUsers = computed(() =>
  allUsers.value.filter(u => u.status === 'approved')
)

const filteredItems = computed(() => {
  let items = allItems.value
  if (itemFilter.value.size) {
    items = items.filter(i => i.size === itemFilter.value.size)
  }
  if (itemFilter.value.status) {
    items = items.filter(i => i.status === itemFilter.value.status)
  }
  return items
})

// 方法
const loadData = async () => {
  try {
    const [lockersRes, pendingRes, usersRes, overdueRes] = await Promise.all([
      getLockers(),
      getPendingUsers(),
      getAllUsers(),
      getOverdueItems()
    ])
    
    lockers.value = lockersRes.data
    pendingUsers.value = pendingRes.data
    allUsers.value = usersRes.data
    overdueItems.value = overdueRes.data
  } catch (error) {
    ElMessage.error('数据加载失败')
  }
}

const handleMenuSelect = (index) => {
  activeTab.value = index
  if (index === 'items') {
    loadAllItems()
  }
}

const approveUser = async (userId) => {
  try {
    await updateUserStatus(userId, 'approved')
    ElMessage.success('用户审批通过')
    loadData()
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

const rejectUser = async (userId) => {
  try {
    await updateUserStatus(userId, 'rejected')
    ElMessage.success('用户已拒绝')
    loadData()
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

const handleStoreItem = async () => {
  if (!storeForm.value.user_id || !storeForm.value.name) {
    ElMessage.warning('请填写用户和物品名称')
    return
  }

  try {
    const payload = {
      name: storeForm.value.name,
      size: storeForm.value.size,
      user_id: storeForm.value.user_id
    }

    // 如果是手动选择，添加柜子ID
    if (storeForm.value.allocation_type === 'manual' && storeForm.value.locker_id) {
      payload.locker_id = storeForm.value.locker_id
    } else {
      // 自动分配时不传locker_id
      delete payload.locker_id
    }

    await storeItem(payload)
    ElMessage.success('物品存入成功')
    storeForm.value = { locker_id: '', user_id: '', name: '', size: 'M', allocation_type: 'auto' }
    loadData()
  } catch (error) {
    let errorMessage = '存入失败'
    if (error.response?.data?.detail) {
      if (Array.isArray(error.response.data.detail)) {
        // 处理数组形式的错误信息
        const errorDetails = error.response.data.detail.map(err => {
          if (err.msg) return err.msg
          return JSON.stringify(err)
        }).join('; ')
        errorMessage += ': ' + errorDetails
      } else if (typeof error.response.data.detail === 'string') {
        errorMessage += ': ' + error.response.data.detail
      } else {
        errorMessage += ': ' + JSON.stringify(error.response.data.detail)
      }
    } else if (error.message) {
      errorMessage += ': ' + (typeof error.message === 'string' ? error.message : JSON.stringify(error.message))
    }
    ElMessage.error(errorMessage)
  }
}

const sendReminder = async (itemId) => {
  try {
    await sendOverdueReminder(itemId)
    ElMessage.success('提醒发送成功')
  } catch (error) {
    ElMessage.error('发送失败')
  }
}

const forceRetrieve = async (itemId) => {
  try {
    await ElMessageBox.confirm('确定要强制取出该物品吗？', '确认操作', {
      type: 'warning'
    })
    
    await forceRetrieveItem(itemId)
    ElMessage.success('强制取出成功')
    loadData()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('操作失败')
    }
  }
}

const beforeUpload = async (file) => {
  try {
    const result = await importUsersCSV(file)
    importResult.value = result.data
    ElMessage.success('用户导入完成')
    loadData()
  } catch (error) {
    ElMessage.error('导入失败')
  }
  return false // 阻止自动上传
}

const downloadUserTemplate = () => {
  const csv = `姓名,编号,用户名,密码,手机号
张三,S001,zhangsan,123456,13800001001
李四,S002,lisi,123456,13800001002
王五,S003,wangwu,123456,13800001003`
  downloadCSV(csv, '用户导入模板.csv')
}

const downloadItemTemplate = () => {
  const csv = `物品名称,用户编号,尺寸
小包裹1,S001,S
中包裹1,S002,M
大箱子1,S003,L`
  downloadCSV(csv, '物品导入模板.csv')
}

const downloadCSV = (content, filename) => {
  const blob = new Blob([content], { type: 'text/csv;charset=utf-8;' })
  const link = document.createElement('a')
  link.href = URL.createObjectURL(blob)
  link.download = filename
  link.click()
}

const loadAllUsers = () => {
  showAllUsers.value = !showAllUsers.value
}

const loadAllItems = async () => {
  itemsLoading.value = true
  try {
    const res = await getAllItems()
    allItems.value = res.data
  } catch (error) {
    ElMessage.error('加载物品列表失败')
  } finally {
    itemsLoading.value = false
  }
}

const beforeItemsUpload = async (file) => {
  try {
    const result = await importItemsCSV(file)
    itemImportResult.value = result.data
    ElMessage.success('物品导入完成')
    loadData()
  } catch (error) {
    let errorMessage = '导入失败'
    if (error.response?.data?.detail) {
      if (Array.isArray(error.response.data.detail)) {
        // 处理数组形式的错误信息
        const errorDetails = error.response.data.detail.map(err => {
          if (err.msg) return err.msg
          return JSON.stringify(err)
        }).join('; ')
        errorMessage += ': ' + errorDetails
      } else if (typeof error.response.data.detail === 'string') {
        errorMessage += ': ' + error.response.data.detail
      } else {
        errorMessage += ': ' + JSON.stringify(error.response.data.detail)
      }
    } else if (error.message) {
      errorMessage += ': ' + (typeof error.message === 'string' ? error.message : JSON.stringify(error.message))
    }
    ElMessage.error(errorMessage)
  }
  return false // 阻止自动上传
}

const handleLogout = () => {
  localStorage.removeItem('token')
  localStorage.removeItem('userInfo')
  router.push('/login')
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.admin-container {
  height: 100vh;
  display: flex;
  flex-direction: column;
}

.header {
  background-color: #409eff;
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

.main-container {
  flex: 1;
  overflow: hidden;
}

.sidebar {
  background-color: #f5f5f5;
  border-right: 1px solid #e6e6e6;
}

.sidebar-menu {
  border: none;
}

.content {
  padding: 20px;
  overflow-y: auto;
}

.locker-grid {
  margin-top: 20px;
}

.locker-card {
  margin-bottom: 20px;
}

.locker-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.locker-code {
  font-weight: bold;
  font-size: 16px;
}

.import-result {
  margin-top: 20px;
  padding: 15px;
  background-color: #f9f9f9;
  border-radius: 4px;
}

.import-result ul {
  margin: 10px 0 0 0;
  padding-left: 20px;
}

.locker-card {
  margin-bottom: 10px;
  transition: all 0.3s;
}

.locker-card.occupied {
  border-left: 3px solid #f56c6c;
}

.locker-card.empty {
  border-left: 3px solid #67c23a;
}

.locker-summary {
  margin-top: 15px;
  padding: 10px;
  background-color: #f5f7fa;
  border-radius: 4px;
  font-weight: bold;
  color: #409eff;
}
</style>