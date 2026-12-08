<template>
    <div style="width: 50%;">
        <el-card>
            <template #header>
                <div style="font-size: 16px; font-weight: bold">修改密码</div>
            </template>

            <el-form ref="formRef" :model="form" :rules="rules" label-width="90px" @submit.prevent>
                <el-form-item label="原密码" prop="oldPassword">
                    <el-input v-model="form.oldPassword" type="password" show-password placeholder="请输入原密码" maxlength="20" />
                </el-form-item>

                <el-form-item label="新密码" prop="newPassword">
                    <el-input v-model="form.newPassword" type="password" show-password placeholder="请输入新密码" maxlength="20" />
                </el-form-item>

                <el-form-item label="确认密码" prop="confirmPassword">
                    <el-input v-model="form.confirmPassword" type="password" show-password placeholder="请再次输入新密码" maxlength="20" />
                </el-form-item>

                <el-form-item>
                    <el-button type="primary" :loading="saving" @click="submit">保存</el-button>
                    <el-button @click="reset">重置</el-button>
                </el-form-item>
            </el-form>
        </el-card>
    </div>
</template>

<script setup>
import { reactive, ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { updatePassword } from '@/api/user'
import { logout } from '@/utils/auth'
import router from '@/router'

const formRef = ref()
const saving = ref(false)

const form = reactive({
    oldPassword: '',
    newPassword: '',
    confirmPassword: ''
})

const validateNewPassword = (rule, value, callback) => {
    const password = value || ''
    if (!password) {
        callback(new Error('请输入新密码'))
        return
    }
    if (password !== password.trim()) {
        callback(new Error('新密码不能包含首尾空格'))
        return
    }
    if (password.length < 6 || password.length > 20) {
        callback(new Error('新密码长度需在 6-20 位之间'))
        return
    }
    if (password === form.oldPassword) {
        callback(new Error('新密码不能与原密码相同'))
        return
    }
    callback()
}

const validateConfirmPassword = (rule, value, callback) => {
    if (!value) {
        callback(new Error('请再次输入新密码'))
        return
    }
    if (value !== form.newPassword) {
        callback(new Error('两次输入的新密码不一致'))
        return
    }
    callback()
}

const rules = {
    oldPassword: [{ required: true, message: '请输入原密码', trigger: 'blur' }],
    newPassword: [
        { required: true, message: '请输入新密码', trigger: 'blur' },
        { validator: validateNewPassword, trigger: 'blur' }
    ],
    confirmPassword: [
        { required: true, message: '请再次输入新密码', trigger: 'blur' },
        { validator: validateConfirmPassword, trigger: 'blur' }
    ]
}

// 新密码变化时重新校验确认密码，避免残留旧的校验结果
watch(
    () => form.newPassword,
    () => {
        if (form.confirmPassword) {
            formRef.value?.validateField('confirmPassword')
        }
    }
)

const submit = async () => {
    const valid = await formRef.value.validate().catch(() => false)
    if (!valid) {
        return
    }
    saving.value = true
    try {
        const response = await updatePassword({
            old_password: form.oldPassword,
            new_password: form.newPassword
        })
        if (response.code === 200) {
            ElMessage.success('密码修改成功，请重新登录')
            formRef.value.resetFields()
            logout()
            router.push('/login')
        }
    } catch {
        // 请求拦截器已显示错误提示。
    } finally {
        saving.value = false
    }
}

const reset = () => {
    formRef.value?.resetFields()
}
</script>

<style scoped>
</style>
