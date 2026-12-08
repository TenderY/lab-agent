<template>
    <div class="user-list-page">
        <div class="page-heading">
            <div>
                <h2>用户管理</h2>
                <p>查看和筛选系统用户</p>
            </div>
            <div class="heading-actions">
                <el-tag type="info">共 {{ total }} 位用户</el-tag>
                <el-button type="primary" @click="openCreateDialog">新增用户</el-button>
            </div>
        </div>

        <el-card shadow="never">
            <el-form class="search-form" :inline="true" @submit.prevent="search">
                <el-form-item label="用户名">
                    <el-input
                        v-model="searchUsername"
                        placeholder="请输入用户名"
                        clearable
                        @keyup.enter="search"
                    />
                </el-form-item>
                <el-form-item>
                    <el-button type="primary" :loading="loading" @click="search">查询</el-button>
                    <el-button :disabled="loading" @click="resetSearch">重置</el-button>
                </el-form-item>
            </el-form>

            <el-table v-loading="loading" :data="users" row-key="id" empty-text="暂无用户" :header-cell-style="{ backgroundColor: '#f5f7fa', color: '#606266' }">
                <el-table-column prop="id" label="ID" width="90" />
                <el-table-column label="头像" width="90">
                    <template #default="{ row }">
                        <el-avatar
                            :src="resolveAvatarUrl(row.avatar) || defaultAvatar"
                            :alt="`${row.username}的头像`"
                            :size="40"
                        />
                    </template>
                </el-table-column>
                <el-table-column prop="username" label="用户名" min-width="150" />
                <el-table-column prop="realname" label="姓名" min-width="150">
                    <template #default="{ row }">
                        {{ row.realname || '-' }}
                    </template>
                </el-table-column>
                <el-table-column prop="email" label="邮箱" min-width="200">
                    <template #default="{ row }">
                        {{ row.email || '-' }}
                    </template>
                </el-table-column>
                <el-table-column prop="mobile" label="手机号" min-width="140">
                    <template #default="{ row }">
                        {{ row.mobile || '-' }}
                    </template>
                </el-table-column>
                <el-table-column label="角色" width="120">
                    <template #default="{ row }">
                        <el-tag :type="row.role === 'admin' ? 'warning' : 'primary'">
                            {{ row.role === 'admin' ? '管理员' : '学生' }}
                        </el-tag>
                    </template>
                </el-table-column>
                <el-table-column label="状态" width="100">
                    <template #default="{ row }">
                        <el-tag :type="row.status === 1 ? 'success' : 'error'">
                            {{ row.status === 1 ? '正常' : '禁用' }}
                        </el-tag>
                    </template>
                </el-table-column>
                <el-table-column label="操作" width="150" fixed="right">
                    <template #default="{ row }">
                        <el-button link type="primary" @click="openEditDialog(row)">编辑</el-button>
                        <el-button
                            link
                            type="danger"
                            :disabled="row.id === userInfo?.id"
                            @click="confirmDelete(row)"
                        >
                            删除
                        </el-button>
                    </template>
                </el-table-column>
            </el-table>

            <div class="pagination">
                <el-pagination
                    v-model:current-page="page"
                    v-model:page-size="pageSize"
                    background
                    layout="total, sizes, prev, pager, next, jumper"
                    :page-sizes="[10, 20, 50]"
                    :total="total"
                    @current-change="loadUsers"
                    @size-change="handleSizeChange"
                />
            </div>
        </el-card>

        <el-dialog
            v-model="dialogVisible"
            :title="dialogMode === 'create' ? '新增用户' : '编辑用户'"
            width="520px"
            :close-on-click-modal="false"
            @closed="resetDialog"
        >
            <el-form ref="userFormRef" :model="userForm" :rules="formRules" label-width="90px">
                <el-form-item label="用户名" prop="username">
                    <el-input
                        v-model="userForm.username"
                        :disabled="dialogMode === 'edit'"
                        maxlength="50"
                        placeholder="请输入用户名"
                    />
                </el-form-item>
                <el-form-item v-if="dialogMode === 'create'" label="初始密码" prop="password">
                    <el-input
                        v-model="userForm.password"
                        type="password"
                        show-password
                        maxlength="20"
                        placeholder="请输入 6-20 位密码"
                    />
                </el-form-item>
                <el-form-item label="姓名" prop="realname">
                    <el-input v-model="userForm.realname" maxlength="50" placeholder="请输入姓名" />
                </el-form-item>
                <el-form-item label="邮箱" prop="email">
                    <el-input v-model="userForm.email" maxlength="50" placeholder="选填" />
                </el-form-item>
                <el-form-item label="手机号" prop="mobile">
                    <el-input v-model="userForm.mobile" maxlength="50" placeholder="选填" />
                </el-form-item>
                <el-form-item label="角色" prop="role">
                    <el-select v-model="userForm.role" style="width: 100%" :disabled="isEditingSelf">
                        <el-option label="学生" value="student" />
                        <el-option label="管理员" value="admin" />
                    </el-select>
                    <div v-if="isEditingSelf" class="form-tip">不能修改自己的角色或状态</div>
                </el-form-item>
                <el-form-item label="状态" prop="status">
                    <el-radio-group v-model="userForm.status" :disabled="isEditingSelf">
                        <el-radio :value="1">正常</el-radio>
                        <el-radio :value="0">禁用</el-radio>
                    </el-radio-group>
                </el-form-item>
            </el-form>
            <template #footer>
                <el-button @click="dialogVisible = false">取消</el-button>
                <el-button type="primary" :loading="submitting" @click="submitUser">
                    {{ dialogMode === 'create' ? '创建' : '保存' }}
                </el-button>
            </template>
        </el-dialog>
    </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { createUser, deleteUser, getUserList, updateUser } from '@/api/user'
import { resolveAvatarUrl } from '@/utils/avatar'
import { useUser } from '@/utils/user'
import defaultAvatar from '@/assets/imgs/logo.png'

const { userInfo } = useUser()
const loading = ref(false)
const submitting = ref(false)
const users = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(10)
const searchUsername = ref('')
const appliedUsername = ref('')
const dialogVisible = ref(false)
const dialogMode = ref('create')
const editingUserId = ref(null)
const userFormRef = ref()
const userForm = reactive({
    username: '',
    password: '',
    realname: '',
    email: '',
    mobile: '',
    role: 'student',
    status: 1
})

const isEditingSelf = computed(
    () => dialogMode.value === 'edit' && editingUserId.value === userInfo.value?.id
)

const formRules = computed(() => ({
    username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
    password:
        dialogMode.value === 'create'
            ? [
                  { required: true, message: '请输入初始密码', trigger: 'blur' },
                  { min: 6, max: 20, message: '密码长度需在 6-20 位之间', trigger: 'blur' }
              ]
            : [],
    realname: [{ required: true, message: '请输入姓名', trigger: 'blur' }]
}))

const loadUsers = async () => {
    loading.value = true
    try {
        const response = await getUserList({
            page: page.value,
            page_size: pageSize.value,
            username: appliedUsername.value || undefined
        })
        if (response.code === 200) {
            users.value = response.data.users
            total.value = response.data.total
        }
    } catch {
        // The request interceptor displays the error message.
    } finally {
        loading.value = false
    }
}

const search = () => {
    appliedUsername.value = searchUsername.value.trim()
    page.value = 1
    loadUsers()
}

const resetSearch = () => {
    searchUsername.value = ''
    appliedUsername.value = ''
    page.value = 1
    loadUsers()
}

const handleSizeChange = () => {
    page.value = 1
    loadUsers()
}

const openCreateDialog = () => {
    dialogMode.value = 'create'
    editingUserId.value = null
    Object.assign(userForm, {
        username: '',
        password: '',
        realname: '',
        email: '',
        mobile: '',
        role: 'student',
        status: 1
    })
    dialogVisible.value = true
}

const openEditDialog = (user) => {
    dialogMode.value = 'edit'
    editingUserId.value = user.id
    Object.assign(userForm, {
        username: user.username,
        password: '',
        realname: user.realname || '',
        email: user.email || '',
        mobile: user.mobile || '',
        role: user.role,
        status: user.status
    })
    dialogVisible.value = true
}

const resetDialog = () => {
    userFormRef.value?.clearValidate()
}

const submitUser = async () => {
    const valid = await userFormRef.value?.validate().catch(() => false)
    if (!valid) {
        return
    }

    submitting.value = true
    try {
        if (dialogMode.value === 'create') {
            await createUser({
                username: userForm.username.trim(),
                password: userForm.password,
                realname: userForm.realname.trim(),
                email: userForm.email.trim() || undefined,
                mobile: userForm.mobile.trim() || undefined,
                role: userForm.role,
                status: userForm.status
            })
            ElMessage.success('用户创建成功')
            page.value = 1
            searchUsername.value = ''
            appliedUsername.value = ''
        } else {
            await updateUser(editingUserId.value, {
                realname: userForm.realname.trim(),
                email: userForm.email.trim(),
                mobile: userForm.mobile.trim(),
                role: userForm.role,
                status: userForm.status
            })
            ElMessage.success('用户信息已更新')
        }
        dialogVisible.value = false
        await loadUsers()
    } catch {
        // The request interceptor displays the error message.
    } finally {
        submitting.value = false
    }
}

const confirmDelete = async (user) => {
    try {
        await ElMessageBox.confirm(
            `确定删除用户“${user.username}”吗？删除后无法恢复。`,
            '删除用户',
            {
                confirmButtonText: '删除',
                cancelButtonText: '取消',
                type: 'warning'
            }
        )
    } catch {
        return
    }

    try {
        await deleteUser(user.id)
        ElMessage.success('用户已删除')
        if (users.value.length === 1 && page.value > 1) {
            page.value -= 1
        }
        await loadUsers()
    } catch {
        // The request interceptor displays the error message.
    }
}

onMounted(() => {
    loadUsers()
})
</script>

<style scoped>
.user-list-page {
    display: flex;
    flex-direction: column;
    gap: 20px;
}

.page-heading {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
}

.heading-actions {
    display: flex;
    align-items: center;
    gap: 12px;
}

.page-heading h2 {
    margin: 0 0 6px;
    font-size: 20px;
}

.page-heading p {
    margin: 0;
    color: var(--el-text-color-secondary);
}

.search-form {
    margin-bottom: 4px;
}

.form-tip {
    width: 100%;
    color: var(--el-text-color-secondary);
    font-size: 12px;
    line-height: 1.5;
}

.pagination {
    display: flex;
    justify-content: flex-end;
    margin-top: 20px;
}

@media (max-width: 700px) {
    .page-heading {
        align-items: flex-start;
        flex-direction: column;
    }

    .pagination {
        justify-content: flex-start;
        overflow-x: auto;
    }
}
</style>