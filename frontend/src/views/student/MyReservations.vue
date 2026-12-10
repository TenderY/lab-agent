<template>
    <div class="my-reservations-page">
        <div class="page-heading">
            <div>
                <h2>我的预约</h2>
                <p>查看预约进度并可取消未完成的预约</p>
            </div>
            <el-tag type="info">共 {{ total }} 条记录</el-tag>
        </div>

        <el-card shadow="never">
            <el-form class="search-form" :inline="true" @submit.prevent="search">
                <el-form-item label="预约状态">
                    <el-select v-model="status" placeholder="全部状态" clearable style="width: 160px">
                        <el-option label="待审核" :value="0" />
                        <el-option label="已通过" :value="1" />
                        <el-option label="已拒绝" :value="2" />
                        <el-option label="已取消" :value="3" />
                    </el-select>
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
                <el-table-column prop="lab_name" label="实验室" min-width="150">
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
                <el-table-column label="备注" min-width="160" show-overflow-tooltip>
                    <template #default="{ row }">{{ row.remark || '-' }}</template>
                </el-table-column>
                <el-table-column label="提交时间" width="160">
                    <template #default="{ row }">{{ formatDateTime(row.create_time) }}</template>
                </el-table-column>
                <el-table-column label="操作" width="110" fixed="right">
                    <template #default="{ row }">
                        <el-button
                            v-if="(row.status === 0 || row.status === 1) && !hasEnded(row)"
                            link
                            type="danger"
                            @click="confirmCancel(row)"
                        >
                            取消预约
                        </el-button>
                        <span v-else>-</span>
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
import { cancelReservation, getMyReservations } from '@/api/reservation'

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
const status = ref(null)

const statusLabel = (value) => STATUS_MAP[value]?.label ?? '未知'
const statusType = (value) => STATUS_MAP[value]?.type ?? 'info'

const formatDateTime = (value) => {
    if (!value) {
        return '-'
    }
    return String(value).replace('T', ' ').slice(0, 16)
}

const loadReservations = async () => {
    loading.value = true
    try {
        const response = await getMyReservations({
            page: page.value,
            page_size: pageSize.value,
            status: status.value === '' || status.value === null ? undefined : status.value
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
    status.value = null
    page.value = 1
    loadReservations()
}

const handleSizeChange = () => {
    page.value = 1
    loadReservations()
}

const hasEnded = (reservation) => {
    const endTime = new Date(`${reservation.date}T${reservation.end_time}:00`)
    return !Number.isNaN(endTime.getTime()) && endTime <= new Date()
}

const confirmCancel = async (reservation) => {
    try {
        await ElMessageBox.confirm(
            `确定取消对“${reservation.lab_name}”在 ${reservation.date} ${reservation.start_time}-${reservation.end_time} 的预约吗？`,
            '取消预约',
            { confirmButtonText: '确定取消', cancelButtonText: '再想想', type: 'warning' }
        )
    } catch {
        return
    }

    try {
        await cancelReservation(reservation.id)
        ElMessage.success('预约已取消')
        await loadReservations()
    } catch {
        // The request interceptor displays the error message.
    }
}

onMounted(() => {
    loadReservations()
})
</script>

<style scoped>
.my-reservations-page {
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
