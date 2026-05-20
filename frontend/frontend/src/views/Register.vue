<template>
  <div class="register-container">
    <div class="register-form">
      <h1>🎓 校园物品柜管理系统</h1>
      <el-card class="register-card">
        <h3>用户注册</h3>
        <el-form :model="form" :rules="rules" ref="registerForm">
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
          <el-form-item prop="name">
            <el-input v-model="form.name" placeholder="姓名" size="large">
              <template #prefix>
                <el-icon><UserFilled /></el-icon>
              </template>
            </el-input>
          </el-form-item>
          <el-form-item prop="user_id">
            <el-input v-model="form.user_id" placeholder="用户编号" size="large">
              <template #prefix>
                <el-icon><Document /></el-icon>
              </template>
            </el-input>
          </el-form-item>
          <el-form-item prop="phone">
            <el-input v-model="form.phone" placeholder="手机号（可选）" size="large">
              <template #prefix>
                <el-icon><Phone /></el-icon>
              </template>
            </el-input>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="handleRegister" :loading="loading" size="large" style="width: 100%">
              注册
            </el-button>
          </el-form-item>
        </el-form>
        <div class="register-footer">
          <span>已有账号？</span>
          <el-link type="primary" @click="$router.push('/login')">立即登录</el-link>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { User, Lock, UserFilled, Document, Phone } from '@element-plus/icons-vue'
import { register } from '../api'
import { ElMessage } from 'element-plus'

const router = useRouter()
const registerForm = ref()
const loading = ref(false)

const form = ref({
  username: '',
  password: '',
  name: '',
  user_id: '',
  phone: ''
})

const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  user_id: [{ required: true, message: '请输入用户编号', trigger: 'blur' }]
}

const handleRegister = async () => {
  try {
    await registerForm.value.validate()
    loading.value = true
    
    await register(form.value)
    ElMessage.success('注册成功，请等待管理员审批')
    router.push('/login')
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '注册失败')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.register-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.register-form {
  width: 400px;
  text-align: center;
}

.register-form h1 {
  color: white;
  margin-bottom: 30px;
  font-size: 28px;
}

.register-card {
  padding: 20px;
}

.register-card h3 {
  margin-bottom: 20px;
  color: #333;
}

.register-footer {
  margin-top: 20px;
  text-align: center;
  color: #666;
}
</style>