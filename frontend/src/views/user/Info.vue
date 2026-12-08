<template>
    <div style="width: 50%;">
        <el-card v-loading="loading">
            <template #header>
                <div style="font-size: 16px; font-weight: bold">个人信息</div>
            </template>

            <el-form ref="formRef" :model="form" :rules="rules" label-width="90px">
                <el-form-item label="头像">
                    <el-upload class="avatar-uploader" :show-file-list="false" accept="image/*"
                        :before-upload="beforeAvatarUpload" :http-request="uploadAvatar">
                        <img v-if="avatarSrc" :src="avatarSrc" class="avatar" alt="头像" />
                        <el-icon v-else class="avatar-uploader-icon">
                            <Plus />
                        </el-icon>
                    </el-upload>
                </el-form-item>
                <el-form-item label="账号">
                    <el-input :model-value="form.username" disabled />
                </el-form-item>
                <el-form-item label="角色">
                    <el-input :model-value="roleText" disabled />
                </el-form-item>
                <el-form-item label="姓名" prop="realname">
                    <el-input v-model="form.realname" placeholder="请输入真实姓名" maxlength="20" show-word-limit clearable />
                </el-form-item>
                <el-form-item label="邮箱" prop="email">
                    <el-input v-model="form.email" placeholder="请输入邮箱" clearable />
                </el-form-item>
                <el-form-item label="手机号" prop="mobile">
                    <el-input v-model="form.mobile" placeholder="请输入手机号" maxlength="11" clearable />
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
import { computed, onMounted, reactive, ref } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { getUserInfo, updateUserInfo } from '@/api/user'
import { uploadFileApi } from '@/api/file'
import { useUser } from '@/utils/user'
import { resolveAvatarUrl } from '@/utils/avatar'

const { userInfo, updateUser } = useUser()

const formRef = ref()
const loading = ref(false)
const saving = ref(false)

const form = reactive({
    username: '',
    realname: '',
    role: '',
    email: '',
    mobile: '',
    avatar: ''
})

// 最近一次与后端一致的数据，用于“重置”
const snapshot = reactive({ ...form })

const roleText = computed(() => (form.role === 'admin' ? '管理员' : '普通用户'))

const avatarSrc = computed(() => resolveAvatarUrl(form.avatar))

const validateRealname = (rule, value, callback) => {
    const realname = (value || '').trim()
    if (!realname) {
        callback(new Error('请输入姓名'))
        return
    }
    if (realname.length > 20) {
        callback(new Error('姓名不能超过 20 个字符'))
        return
    }
    callback()
}

const validateEmail = (rule, value, callback) => {
    const email = (value || '').trim()
    if (!email) {
        callback()
        return
    }
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
        callback(new Error('请输入正确的邮箱地址'))
        return
    }
    callback()
}

const validateMobile = (rule, value, callback) => {
    const mobile = (value || '').trim()
    if (!mobile) {
        callback()
        return
    }
    if (!/^1[3-9]\d{9}$/.test(mobile)) {
        callback(new Error('请输入正确的 11 位手机号'))
        return
    }
    callback()
}

const rules = {
    realname: [
        { required: true, message: '请输入姓名', trigger: 'blur' },
        { validator: validateRealname, trigger: 'blur' }
    ],
    email: [{ validator: validateEmail, trigger: 'blur' }],
    mobile: [{ validator: validateMobile, trigger: 'blur' }]
}

const fillForm = (user = {}) => {
    Object.assign(form, {
        username: user.username ?? '',
        realname: user.realname ?? '',
        role: user.role ?? '',
        email: user.email ?? '',
        mobile: user.mobile ?? '',
        avatar: user.avatar ?? ''
    })
    Object.assign(snapshot, form)
    formRef.value?.clearValidate()
}

const loadUser = async () => {
    loading.value = true
    try {
        const response = await getUserInfo()
        if (response.code === 200) {
            fillForm(response.data)
            updateUser(response.data)
        }
    } catch {
        // 请求拦截器已显示错误提示。
    } finally {
        loading.value = false
    }
}

const beforeAvatarUpload = (file) => {
    if (!file.type?.startsWith('image/')) {
        ElMessage.error('只能上传图片文件')
        return false
    }
    if (file.size > 2 * 1024 * 1024) {
        ElMessage.error('图片不能超过 2MB')
        return false
    }
    return true
}

const uploadAvatar = async ({ file }) => {
    try {
        const response = await uploadFileApi(file)
        if (response.code === 200) {
            form.avatar = response.data.url
            // 立即同步到本地用户信息，右上角头像实时更新
            updateUser({ ...userInfo.value, avatar: form.avatar })
            ElMessage.success('头像上传成功')
        }
    } catch {
        // 请求拦截器已显示错误提示。
    }
}

const submit = async () => {
    const valid = await formRef.value.validate().catch(() => false)
    if (!valid) {
        return
    }
    saving.value = true
    try {
        const response = await updateUserInfo({
            realname: form.realname.trim(),
            email: form.email.trim(),
            mobile: form.mobile.trim(),
            // 未设置头像时不下发空字符串，保持后端原值
            avatar: form.avatar || undefined
        })
        if (response.code === 200) {
            fillForm(response.data)
            updateUser(response.data)
            ElMessage.success('保存成功')
        }
    } catch {
        // 请求拦截器已显示错误提示。
    } finally {
        saving.value = false
    }
}

const reset = () => {
    Object.assign(form, snapshot)
    formRef.value?.clearValidate()
    updateUser({ ...userInfo.value, avatar: snapshot.avatar })
}

onMounted(() => {
    fillForm(userInfo.value || {})
    loadUser()
})
</script>

<style scoped>
.avatar {
    width: 100px;
    height: 100px;
    border-radius: 6px;
    object-fit: cover;
    display: block;
}

.avatar-uploader :deep(.el-upload) {
    width: 100px;
    height: 100px;
    border: 1px dashed var(--el-border-color-darker);
    border-radius: 6px;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    overflow: hidden;
}

.avatar-uploader :deep(.el-upload:hover) {
    border-color: var(--el-color-primary);
}

.avatar-uploader-icon {
    font-size: 24px;
    color: var(--el-text-color-placeholder);
}
</style>
