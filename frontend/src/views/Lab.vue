<template>
    <div class="lab-list-page">
        <div class="page-heading">
            <div>
                <h2>实验室管理</h2>
                <p>查看和维护实验室信息</p>
            </div>
            <div class="heading-actions">
                <el-tag type="info">共 {{ total }} 个实验室</el-tag>
                <el-button v-if="isAdmin" type="primary" @click="openCreateDialog">新增实验室</el-button>
            </div>
        </div>

        <el-card shadow="never">
            <el-form class="search-form" :inline="true" @submit.prevent="search">
                <el-form-item label="实验室名称">
                    <el-input
                        v-model="searchName"
                        placeholder="请输入实验室名称"
                        clearable
                        @keyup.enter="search"
                    />
                </el-form-item>
                <el-form-item>
                    <el-button type="primary" :loading="loading" @click="search">查询</el-button>
                    <el-button :disabled="loading" @click="resetSearch">重置</el-button>
                </el-form-item>
            </el-form>

            <el-table
                v-loading="loading"
                :data="labs"
                row-key="id"
                empty-text="暂无实验室"
                :header-cell-style="{ backgroundColor: '#f5f7fa', color: '#606266' }"
            >
                <el-table-column prop="id" label="ID" width="90" />
                <el-table-column label="图片" width="100">
                    <template #default="{ row }">
                        <el-image
                            v-if="row.img"
                            :src="resolveAvatarUrl(row.img)"
                            :preview-src-list="[resolveAvatarUrl(row.img)]"
                            preview-teleported
                            fit="cover"
                            class="lab-image"
                        />
                        <span v-else>-</span>
                    </template>
                </el-table-column>
                <el-table-column prop="name" label="实验室名称" min-width="160" />
                <el-table-column prop="location" label="位置" min-width="140">
                    <template #default="{ row }">
                        {{ row.location || '-' }}
                    </template>
                </el-table-column>
                <el-table-column prop="capacity" label="容量" width="100" />
                <el-table-column label="开放时间" min-width="160">
                    <template #default="{ row }">
                        {{ formatOpenTime(row) }}
                    </template>
                </el-table-column>
                <el-table-column label="状态" width="100">
                    <template #default="{ row }">
                        <el-tag :type="row.status === 1 ? 'success' : 'error'">
                            {{ row.status === 1 ? '启用' : '停用' }}
                        </el-tag>
                    </template>
                </el-table-column>
                <el-table-column v-if="isAdmin" label="操作" width="150" fixed="right">
                    <template #default="{ row }">
                        <el-button link type="primary" @click="openEditDialog(row)">编辑</el-button>
                        <el-button link type="danger" @click="confirmDelete(row)">删除</el-button>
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
                    @current-change="loadLabs"
                    @size-change="handleSizeChange"
                />
            </div>
        </el-card>

        <el-dialog
            v-model="dialogVisible"
            :title="dialogMode === 'create' ? '新增实验室' : '编辑实验室'"
            width="560px"
            :close-on-click-modal="false"
            @closed="resetDialog"
        >
            <el-form ref="labFormRef" :model="labForm" :rules="formRules" label-width="100px">
                <el-form-item label="名称" prop="name">
                    <el-input v-model="labForm.name" maxlength="100" placeholder="请输入实验室名称" />
                </el-form-item>
                <el-form-item label="位置" prop="location">
                    <el-input v-model="labForm.location" maxlength="100" placeholder="选填" />
                </el-form-item>
                <el-form-item label="容量" prop="capacity">
                    <el-input-number v-model="labForm.capacity" :min="0" :max="10000" style="width: 100%" />
                </el-form-item>
                <el-form-item label="开放时间" prop="open_time">
                    <el-time-picker
                        v-model="labForm.open_time"
                        format="HH:mm"
                        value-format="HH:mm"
                        placeholder="选择开放时间"
                        style="width: 100%"
                    />
                </el-form-item>
                <el-form-item label="关闭时间" prop="close_time">
                    <el-time-picker
                        v-model="labForm.close_time"
                        format="HH:mm"
                        value-format="HH:mm"
                        placeholder="选择关闭时间"
                        style="width: 100%"
                    />
                </el-form-item>
                <el-form-item label="图片">
                    <el-upload
                        class="lab-uploader"
                        :show-file-list="false"
                        accept="image/*"
                        :before-upload="beforeImgUpload"
                        :http-request="uploadImg"
                    >
                        <img v-if="labForm.img" :src="resolveAvatarUrl(labForm.img)" class="lab-uploader-preview" alt="实验室图片" />
                        <el-icon v-else class="lab-uploader-icon">
                            <Plus />
                        </el-icon>
                    </el-upload>
                </el-form-item>
                <el-form-item label="描述" prop="description">
                    <el-input
                        v-model="labForm.description"
                        type="textarea"
                        :rows="3"
                        maxlength="500"
                        show-word-limit
                        placeholder="选填"
                    />
                </el-form-item>
                <el-form-item label="状态" prop="status">
                    <el-radio-group v-model="labForm.status">
                        <el-radio :value="1">启用</el-radio>
                        <el-radio :value="0">停用</el-radio>
                    </el-radio-group>
                </el-form-item>
            </el-form>
            <template #footer>
                <el-button @click="dialogVisible = false">取消</el-button>
                <el-button type="primary" :loading="submitting" @click="submitLab">
                    {{ dialogMode === 'create' ? '创建' : '保存' }}
                </el-button>
            </template>
        </el-dialog>
    </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { createLab, deleteLab, getLabList, updateLab } from '@/api/lab'
import { uploadFileApi } from '@/api/file'
import { resolveAvatarUrl } from '@/utils/avatar'
import { useUser } from '@/utils/user'

const { userInfo } = useUser()
const isAdmin = computed(() => userInfo.value?.role === 'admin')

const loading = ref(false)
const submitting = ref(false)
const labs = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(10)
const searchName = ref('')
const appliedName = ref('')
const dialogVisible = ref(false)
const dialogMode = ref('create')
const editingLabId = ref(null)
const labFormRef = ref()

const labForm = reactive({
    name: '',
    location: '',
    capacity: 0,
    open_time: '',
    close_time: '',
    description: '',
    img: '',
    status: 1
})

const validateCloseTime = (rule, value, callback) => {
    if (labForm.open_time && value && value <= labForm.open_time) {
        callback(new Error('关闭时间需晚于开放时间'))
        return
    }
    callback()
}

const formRules = {
    name: [{ required: true, message: '请输入实验室名称', trigger: 'blur' }],
    capacity: [{ type: 'number', min: 0, message: '容量不能小于 0', trigger: 'blur' }],
    close_time: [{ validator: validateCloseTime, trigger: 'change' }]
}

const formatOpenTime = (lab) => {
    if (lab.open_time && lab.close_time) {
        return `${lab.open_time} - ${lab.close_time}`
    }
    return lab.open_time || lab.close_time || '-'
}

const loadLabs = async () => {
    loading.value = true
    try {
        const response = await getLabList({
            page: page.value,
            page_size: pageSize.value,
            name: appliedName.value || undefined
        })
        if (response.code === 200) {
            labs.value = response.data.labs
            total.value = response.data.total
        }
    } catch {
        // The request interceptor displays the error message.
    } finally {
        loading.value = false
    }
}

const search = () => {
    appliedName.value = searchName.value.trim()
    page.value = 1
    loadLabs()
}

const resetSearch = () => {
    searchName.value = ''
    appliedName.value = ''
    page.value = 1
    loadLabs()
}

const handleSizeChange = () => {
    page.value = 1
    loadLabs()
}

const fillForm = (lab = {}) => {
    Object.assign(labForm, {
        name: lab.name ?? '',
        location: lab.location ?? '',
        capacity: lab.capacity ?? 0,
        open_time: lab.open_time ?? '',
        close_time: lab.close_time ?? '',
        description: lab.description ?? '',
        img: lab.img ?? '',
        status: lab.status ?? 1
    })
    labFormRef.value?.clearValidate()
}

const openCreateDialog = () => {
    dialogMode.value = 'create'
    editingLabId.value = null
    fillForm()
    dialogVisible.value = true
}

const openEditDialog = (lab) => {
    dialogMode.value = 'edit'
    editingLabId.value = lab.id
    fillForm(lab)
    dialogVisible.value = true
}

const resetDialog = () => {
    labFormRef.value?.clearValidate()
}

const beforeImgUpload = (file) => {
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

const uploadImg = async ({ file }) => {
    try {
        const response = await uploadFileApi(file)
        if (response.code === 200) {
            labForm.img = response.data.url
            ElMessage.success('图片上传成功')
        }
    } catch {
        // The request interceptor displays the error message.
    }
}

const submitLab = async () => {
    const valid = await labFormRef.value?.validate().catch(() => false)
    if (!valid) {
        return
    }

    const payload = {
        name: labForm.name.trim(),
        location: labForm.location.trim(),
        capacity: labForm.capacity ?? 0,
        open_time: labForm.open_time,
        close_time: labForm.close_time,
        description: labForm.description.trim(),
        img: labForm.img,
        status: labForm.status
    }

    submitting.value = true
    try {
        if (dialogMode.value === 'create') {
            await createLab(payload)
            ElMessage.success('实验室创建成功')
            page.value = 1
            searchName.value = ''
            appliedName.value = ''
        } else {
            await updateLab(editingLabId.value, payload)
            ElMessage.success('实验室信息已更新')
        }
        dialogVisible.value = false
        await loadLabs()
    } catch {
        // The request interceptor displays the error message.
    } finally {
        submitting.value = false
    }
}

const confirmDelete = async (lab) => {
    try {
        await ElMessageBox.confirm(
            `确定删除实验室“${lab.name}”吗？删除后无法恢复。`,
            '删除实验室',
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
        await deleteLab(lab.id)
        ElMessage.success('实验室已删除')
        if (labs.value.length === 1 && page.value > 1) {
            page.value -= 1
        }
        await loadLabs()
    } catch {
        // The request interceptor displays the error message.
    }
}

onMounted(() => {
    loadLabs()
})
</script>

<style scoped>
.lab-list-page {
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

.lab-image {
    width: 60px;
    height: 60px;
    border-radius: 6px;
    display: block;
}

.lab-uploader :deep(.el-upload) {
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

.lab-uploader :deep(.el-upload:hover) {
    border-color: var(--el-color-primary);
}

.lab-uploader-preview {
    width: 100px;
    height: 100px;
    object-fit: cover;
    display: block;
}

.lab-uploader-icon {
    font-size: 24px;
    color: var(--el-text-color-placeholder);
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
