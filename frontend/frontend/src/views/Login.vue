<template>
  <div class="login-container">
    <div class="login-form">
      <h1>🎓 校园物品柜管理系统</h1>
      <el-card class="login-card">
        <h3>用户登录</h3>
        <el-form :model="form" :rules="rules" ref="loginForm">
          <el-form-item prop="username">
            <el-input v-model="form.username" placeholder="用户名" size="large">
              <template #prefix>
                <el-icon><User /></el-icon>
              </template>
            </el-input>
          </el-form-item>
          <el-form-item prop="password">
            <el-input v-model="form.password" type="password" placeholder="密码" size="large" show-password>
              <template #prefix>
                <el-icon><Lock /></el-icon>
              </template>
            </el-input>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="handleLogin" :loading="loading" size="large" style="width: 100%">
              登录
            </el-button>
          </el-form-item>
        </el-form>
        <div class="login-footer">
          <span>还没有账号？</span>
          <el-link type="primary" @click="$router.push('/register')">立即注册</el-link>
        </div>
        <div class="admin-tip">
          <p>管理员账号：admin / admin123</p>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { User, Lock } from '@element-plus/icons-vue'
import { login } from '../api'
import { ElMessage } from 'element-plus'

const router = useRouter()
const loginForm = ref()
const loading = ref(false)

const form = ref({
  username: '',
  password: ''
})

const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

const handleLogin = async () => {
  try {
    await loginForm.value.validate()
    loading.value = true
    
    const response = await login(form.value)
    const { access_token, user_type, user_id } = response.data
    
    localStorage.setItem('token', access_token)
    localStorage.setItem('userInfo', JSON.stringify({
      username: form.value.username,
      user_type: user_type,
      user_id: user_id
    }))
    
    ElMessage.success('登录成功')
    
    if (user_type === 'admin') {
      router.push('/admin')
    } else {
      router.push('/user')
    }
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '登录失败')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.login-form {
  width: 400px;
  text-align: center;
}

.login-form h1 {
  color: white;
  margin-bottom: 30px;
  font-size: 28px;
}

.login-card {
  padding: 20px;
}

.login-card h3 {
  margin-bottom: 20px;
  color: #333;
}

.login-footer {
  margin-top: 20px;
  text-align: center;
  color: #666;
}

.admin-tip {
  margin-top: 15px;
  padding: 10px;
  background-color: #f5f5f5;
  border-radius: 4px;
  font-size: 12px;
  color: #666;
}

.admin-tip p {
  margin: 0;
}
</style>