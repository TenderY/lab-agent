<template>
    <div class="reservation-manage-page">
        <div class="page-heading">
            <div>
                <h2>预约管理</h2>
                <p>审核学生提交的实验室预约</p>
            </div>
            <el-tag type="info">共 {{ total }} 条记录</el-tag>
        </div>

        <el-card shadow="never">
            <el-form class="search-form" :inline="true" @submit.prevent="search">
                <el-form-item label="用户">
                    <el-input v-model="keyword" placeholder="用户名/姓名" clearable @keyup.enter="search" />
                </el-form-item>
                <el-form-item label="实验室">
                    <el-select v-model="labId" placeholder="全部实验室" clearable filterable style="width: 180px">
                        <el-option v-for="lab in labOptions" :key="lab.id" :label="lab.name" :value="lab.id" />
                    </el-select>
                </el-form-item>
                <el-form-item label="状态">
                    <el-select v-model="status" placeholder="全部状态" clearable style="width: 140px">
                        <el-option label="待审核" :value="0" />
                        <el-option label="已通过" :value="1" />
                        <el-option label="已拒绝" :value="2" />
                        <el-option label="已取消" :value="3" />
                    </el-select>
                </el-form-item>
                <el-form-item label="日期">
                    <el-date-picker
                        v-model="date"
                        type="date"
                        value-format="YYYY-MM-DD"
                        placeholder="选择日期"
                        clearable
                        style="width: 160px"
                    />
                </el-form-item>
                <el-form-item>
                    <el-button type="primary" :loading="loading" @click="search">查询</el-button>
                    <el-button :disabled="loading" @click="resetSearch">重置</el-button>
                </el-form-item>
            </el-form>

            <el-table
                v-loading="loading"
                :data="reservations"
                row-key="id"
                empty-text="暂无预约记录"
                :header-cell-style="{ backgroundColor: '#f5f7fa', color: '#606266' }"
            >
                <el-table-column prop="id" label="ID" width="80" />
                <el-table-column label="用户" min-width="140">
                    <template #default="{ row }">
                        {{ row.realname || row.username || '-' }}
                        <span class="username">（{{ row.username }}）</span>
                    </template>
                </el-table-column>
                <el-table-column prop="lab_name" label="实验室" min-width="140">
                    <template #default="{ row }">{{ row.lab_name || '-' }}</template>
                </el-table-column>
                <el-table-column label="设备" min-width="120">
                    <template #default="{ row }">{{ row.equipment_name || '仅预约实验室' }}</template>
                </el-table-column>
                <el-table-column prop="date" label="预约日期" width="130" />
                <el-table-column label="时间段" width="150">
                    <template #default="{ row }">{{ row.start_time }} - {{ row.end_time }}</template>
                </el-table-column>
                <el-table-column label="状态" width="100">
                    <template #default="{ row }">
                        <el-tag :type="statusType(row.status)">{{ statusLabel(row.status) }}</el-tag>
                    </template>
                </el-table-column>
                <el-table-column label="备注" min-width="150" show-overflow-tooltip>
                    <template #default="{ row }">{{ row.remark || '-' }}</template>
                </el-table-column>
                <el-table-column label="提交时间" width="160">
                    <template #default="{ row }">{{ formatDateTime(row.create_time) }}</template>
                </el-table-column>
                <el-table-column label="操作" width="190" fixed="right">
                    <template #default="{ row }">
                        <template v-if="row.status === 0">
                            <el-button link type="success" @click="review(row, 1)">通过</el-button>
                            <el-button link type="warning" @click="review(row, 2)">拒绝</el-button>
                        </template>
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
                    @current-change="loadReservations"
                    @size-change="handleSizeChange"
                />
            </div>
        </el-card>
    </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getLabList } from '@/api/lab'
import {
    deleteReservation,
    getReservationList,
    updateReservationStatus
} from '@/api/reservation'

const STATUS_MAP = {
    0: { label: '待审核', type: 'warning' },
    1: { label: '已通过', type: 'success' },
    2: { label: '已拒绝', type: 'danger' },
    3: { label: '已取消', type: 'info' }
}

const loading = ref(false)
const reservations = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(10)
const keyword = ref('')
const labId = ref(null)
const status = ref(null)
const date = ref('')
const labOptions = ref([])

const statusLabel = (value) => STATUS_MAP[value]?.label ?? '未知'
const statusType = (value) => STATUS_MAP[value]?.type ?? 'info'

const formatDateTime = (value) => {
    if (!value) {
        return '-'
    }
    return String(value).replace('T', ' ').slice(0, 16)
}

const toParam = (value) =>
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

const loadReservations = async () => {
    loading.value = true
    try {
        const response = await getReservationList({
            page: page.value,
            page_size: pageSize.value,
            keyword: keyword.value.trim() || undefined,
            lab_id: toParam(labId.value),
            status: toParam(status.value),
            date: date.value || undefined
        })
        if (response.code === 200) {
            reservations.value = response.data.reservations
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
    loadReservations()
}

const resetSearch = () => {
    keyword.value = ''
    labId.value = null
    status.value = null
    date.value = ''
    page.value = 1
    loadReservations()
}

const handleSizeChange = () => {
    page.value = 1
    loadReservations()
}

const review = async (reservation, nextStatus) => {
    const actionText = nextStatus === 1 ? '通过' : '拒绝'
    try {
        await ElMessageBox.confirm(
            `确定${actionText}“${reservation.realname || reservation.username}”的这条预约吗？`,
            `${actionText}预约`,
            { confirmButtonText: `确定${actionText}`, cancelButtonText: '取消', type: 'warning' }
        )
    } catch {
        return
    }

    try {
        await updateReservationStatus(reservation.id, nextStatus)
        ElMessage.success(`预约已${actionText}`)
        await loadReservations()
    } catch {
        // The request interceptor displays the error message.
    }
}

const confirmDelete = async (reservation) => {
    try {
        await ElMessageBox.confirm(
            '确定删除这条预约记录吗？删除后无法恢复。',
            '删除预约',
            { confirmButtonText: '删除', cancelButtonText: '取消', type: 'warning' }
        )
    } catch {
        return
    }

    try {
        await deleteReservation(reservation.id)
        ElMessage.success('预约记录已删除')
        if (reservations.value.length === 1 && page.value > 1) {
            page.value -= 1
        }
        await loadReservations()
    } catch {
        // The request interceptor displays the error message.
    }
}

onMounted(() => {
    loadLabOptions()
    loadReservations()
})
</script>

<style scoped>
.reservation-manage-page {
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

.username {
    color: var(--el-text-color-secondary);
    font-size: 12px;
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
