<template>
    <div class="equ-list-page">
        <div class="page-heading">
            <div>
                <h2>设备列表管理</h2>
                <p>查看和维护实验室设备信息</p>
            </div>
            <div class="heading-actions">
                <el-tag type="info">共 {{ total }} 台设备</el-tag>
                <el-button v-if="isAdmin" type="primary" @click="openCreateDialog">新增设备</el-button>
            </div>
        </div>

        <el-card shadow="never">
            <el-form class="search-form" :inline="true" @submit.prevent="search">
                <el-form-item label="设备名称">
                    <el-input
                        v-model="searchName"
                        placeholder="请输入设备名称"
                        clearable
                        @keyup.enter="search"
                    />
                </el-form-item>
                <el-form-item label="所属实验室">
                    <el-select
                        v-model="searchLabId"
                        placeholder="全部实验室"
                        clearable
                        filterable
                        style="width: 200px"
                    >
                        <el-option
                            v-for="lab in labOptions"
                            :key="lab.id"
                            :label="lab.name"
                            :value="lab.id"
                        />
                    </el-select>
                </el-form-item>
                <el-form-item label="状态">
                    <el-select
                        v-model="searchStatus"
                        placeholder="全部状态"
                        clearable
                        style="width: 140px"
                    >
                        <el-option label="启用" :value="1" />
                        <el-option label="停用" :value="0" />
                    </el-select>
                </el-form-item>
                <el-form-item>
                    <el-button type="primary" :loading="loading" @click="search">查询</el-button>
                    <el-button :disabled="loading" @click="resetSearch">重置</el-button>
                </el-form-item>
            </el-form>

            <el-table
                v-loading="loading"
                :data="equipments"
                row-key="id"
                empty-text="暂无设备"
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
                            class="equ-image"
                        />
                        <span v-else>-</span>
                    </template>
                </el-table-column>
                <el-table-column prop="name" label="设备名称" min-width="160" />
                <el-table-column label="所属实验室" min-width="160">
                    <template #default="{ row }">
                        {{ row.lab_name || labNameOf(row.lab_id) }}
                    </template>
                </el-table-column>
                <el-table-column label="规格" min-width="140">
                    <template #default="{ row }">
                        {{ row.specification || '-' }}
                    </template>
                </el-table-column>
                <el-table-column prop="quantity" label="数量" width="90" />
                <el-table-column label="状态" width="100">
                    <template #default="{ row }">
                        <el-tag :type="row.status === 1 ? 'success' : 'error'">
                            {{ row.status === 1 ? '启用' : '停用' }}
                        </el-tag>
                    </template>
                </el-table-column>
                <el-table-column label="描述" min-width="180" show-overflow-tooltip>
                    <template #default="{ row }">
                        {{ row.description || '-' }}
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
                    @current-change="loadEquipments"
                    @size-change="handleSizeChange"
                />
            </div>
        </el-card>

        <el-dialog
            v-model="dialogVisible"
            :title="dialogMode === 'create' ? '新增设备' : '编辑设备'"
            width="560px"
            :close-on-click-modal="false"
            @closed="resetDialog"
        >
            <el-form ref="equFormRef" :model="equForm" :rules="formRules" label-width="100px">
                <el-form-item label="所属实验室" prop="lab_id">
                    <el-select
                        v-model="equForm.lab_id"
                        placeholder="请选择实验室"
                        filterable
                        style="width: 100%"
                    >
                        <el-option
                            v-for="lab in labOptions"
                            :key="lab.id"
                            :label="lab.name"
                            :value="lab.id"
                        />
                    </el-select>
                </el-form-item>
                <el-form-item label="设备名称" prop="name">
                    <el-input v-model="equForm.name" maxlength="100" placeholder="请输入设备名称" />
                </el-form-item>
                <el-form-item label="规格" prop="specification">
                    <el-input v-model="equForm.specification" maxlength="100" placeholder="选填" />
                </el-form-item>
                <el-form-item label="数量" prop="quantity">
                    <el-input-number v-model="equForm.quantity" :min="0" :max="100000" style="width: 100%" />
                </el-form-item>
                <el-form-item label="图片">
                    <el-upload
                        class="equ-uploader"
                        :show-file-list="false"
                        accept="image/*"
                        :before-upload="beforeImgUpload"
                        :http-request="uploadImg"
                    >
                        <img v-if="equForm.img" :src="resolveAvatarUrl(equForm.img)" class="equ-uploader-preview" alt="设备图片" />
                        <el-icon v-else class="equ-uploader-icon">
                            <Plus />
                        </el-icon>
                    </el-upload>
                </el-form-item>
                <el-form-item label="描述" prop="description">
                    <el-input
                        v-model="equForm.description"
                        type="textarea"
                        :rows="3"
                        maxlength="500"
                        show-word-limit
                        placeholder="选填"
                    />
                </el-form-item>
                <el-form-item label="状态" prop="status">
                    <el-radio-group v-model="equForm.status">
                        <el-radio :value="1">启用</el-radio>
                        <el-radio :value="0">停用</el-radio>
                    </el-radio-group>
                </el-form-item>
            </el-form>
            <template #footer>
                <el-button @click="dialogVisible = false">取消</el-button>
                <el-button type="primary" :loading="submitting" @click="submitEquipment">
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
import { createEquipment, deleteEquipment, getEquipmentList, updateEquipment } from '@/api/equ'
import { getLabList } from '@/api/lab'
import { uploadFileApi } from '@/api/file'
import { resolveAvatarUrl } from '@/utils/avatar'
import { useUser } from '@/utils/user'

const { userInfo } = useUser()

const isAdmin = computed(() => userInfo.value?.role === 'admin')

const loading = ref(false)
const submitting = ref(false)
const equipments = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(10)
const searchName = ref('')
const searchLabId = ref(null)
const searchStatus = ref(null)
const dialogVisible = ref(false)
const dialogMode = ref('create')
const editingEquId = ref(null)
const equFormRef = ref()
const labOptions = ref([])

const equForm = reactive({
    lab_id: null,
    name: '',
    specification: '',
    quantity: 1,
    description: '',
    img: '',
    status: 1
})

const formRules = {
    lab_id: [{ required: true, message: '请选择所属实验室', trigger: 'change' }],
    name: [{ required: true, message: '请输入设备名称', trigger: 'blur' }],
    quantity: [{ type: 'number', min: 0, message: '数量不能小于 0', trigger: 'blur' }]
}

const labNameOf = (labId) => {
    const lab = labOptions.value.find((item) => item.id === labId)
    return lab ? lab.name : '-'
}

// 过滤空值，同时保留 0（如状态“停用”）
const toQueryParam = (value) =>
    value === '' || value === null || value === undefined ? undefined : value

const loadLabOptions = async () => {
    try {
        const response = await getLabList({ page: 1, page_size: 1000 })
        if (response.code === 200) {
            labOptions.value = response.data.labs
        }
    } catch {
        // The request interceptor displays the error message.
    }
}

const loadEquipments = async () => {
    loading.value = true
    try {
        const response = await getEquipmentList({
            page: page.value,
            page_size: pageSize.value,
            name: searchName.value.trim() || undefined,
            lab_id: toQueryParam(searchLabId.value),
            status: toQueryParam(searchStatus.value)
        })
        if (response.code === 200) {
            equipments.value = response.data.equipments
            total.value = response.data.total
        }
    } catch {
        // The request interceptor displays the error message.
    } finally {
        loading.value = false
    }
}

const search = () => {
    page.value = 1
    loadEquipments()
}

const resetSearch = () => {
    searchName.value = ''
    searchLabId.value = null
    searchStatus.value = null
    page.value = 1
    loadEquipments()
}

const handleSizeChange = () => {
    page.value = 1
    loadEquipments()
}

const fillForm = (equipment = {}) => {
    Object.assign(equForm, {
        lab_id: equipment.lab_id ?? null,
        name: equipment.name ?? '',
        specification: equipment.specification ?? '',
        quantity: equipment.quantity ?? 1,
        description: equipment.description ?? '',
        img: equipment.img ?? '',
        status: equipment.status ?? 1
    })
    equFormRef.value?.clearValidate()
}

const openCreateDialog = () => {
    dialogMode.value = 'create'
    editingEquId.value = null
    fillForm()
    dialogVisible.value = true
}

const openEditDialog = (equipment) => {
    dialogMode.value = 'edit'
    editingEquId.value = equipment.id
    fillForm(equipment)
    dialogVisible.value = true
}

const resetDialog = () => {
    equFormRef.value?.clearValidate()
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
            equForm.img = response.data.url
            ElMessage.success('图片上传成功')
        }
    } catch {
        // The request interceptor displays the error message.
    }
}

const submitEquipment = async () => {
    const valid = await equFormRef.value?.validate().catch(() => false)
    if (!valid) {
        return
    }

    const payload = {
        lab_id: equForm.lab_id,
        name: equForm.name.trim(),
        specification: equForm.specification.trim(),
        quantity: equForm.quantity ?? 0,
        description: equForm.description.trim(),
        img: equForm.img,
        status: equForm.status
    }

    submitting.value = true
    try {
        if (dialogMode.value === 'create') {
            await createEquipment(payload)
            ElMessage.success('设备创建成功')
            page.value = 1
        } else {
            await updateEquipment(editingEquId.value, payload)
            ElMessage.success('设备信息已更新')
        }
        dialogVisible.value = false
        await loadEquipments()
    } catch {
        // The request interceptor displays the error message.
    } finally {
        submitting.value = false
    }
}

const confirmDelete = async (equipment) => {
    try {
        await ElMessageBox.confirm(
            `确定删除设备“${equipment.name}”吗？删除后无法恢复。`,
            '删除设备',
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
        await deleteEquipment(equipment.id)
        ElMessage.success('设备已删除')
        if (equipments.value.length === 1 && page.value > 1) {
            page.value -= 1
        }
        await loadEquipments()
    } catch {
        // The request interceptor displays the error message.
    }
}

onMounted(() => {
    loadLabOptions()
    loadEquipments()
})
</script>

<style scoped>
.equ-list-page {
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

.equ-image {
    width: 60px;
    height: 60px;
    border-radius: 6px;
    display: block;
}

.equ-uploader :deep(.el-upload) {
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

.equ-uploader :deep(.el-upload:hover) {
    border-color: var(--el-color-primary);
}

.equ-uploader-preview {
    width: 100px;
    height: 100px;
    object-fit: cover;
    display: block;
}

.equ-uploader-icon {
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
