<template>
    <div class="lab-square-page">
        <div class="page-heading">
            <div>
                <h2>实验室列表</h2>
                <p>浏览实验室信息，查看设备并预约</p>
            </div>
            <el-tag type="info">共 {{ total }} 个实验室</el-tag>
        </div>

        <el-card shadow="never" class="search-card">
            <el-form class="search-form" :inline="true" @submit.prevent="search">
                <el-form-item label="实验室名称">
                    <el-input
                        v-model="searchName"
                        placeholder="请输入实验室名称"
                        clearable
                        @keyup.enter="search"
                    />
                </el-form-item>
                <el-form-item label="查看日期">
                    <el-date-picker
                        v-model="viewDate"
                        type="date"
                        value-format="YYYY-MM-DD"
                        placeholder="选择日期"
                        :clearable="false"
                        style="width: 160px"
                        @change="loadOccupied"
                    />
                </el-form-item>
                <el-form-item>
                    <el-button type="primary" :loading="loading" @click="search">查询</el-button>
                    <el-button :disabled="loading" @click="resetSearch">重置</el-button>
                </el-form-item>
            </el-form>
        </el-card>

        <div v-loading="loading" class="lab-grid-wrap">
            <div v-if="labs.length" class="lab-grid">
                <el-card
                    v-for="lab in labs"
                    :key="lab.id"
                    class="lab-card"
                    shadow="hover"
                    :body-style="{ padding: 0 }"
                >
                    <div class="lab-cover">
                        <el-image
                            v-if="lab.img"
                            :src="resolveAvatarUrl(lab.img)"
                            fit="cover"
                            class="lab-cover-img"
                        />
                        <div v-else class="lab-cover-placeholder">
                            <el-icon><OfficeBuilding /></el-icon>
                        </div>
                        <el-tag class="lab-status" :type="lab.status === 1 ? 'success' : 'error'" effect="dark">
                            {{ lab.status === 1 ? '开放中' : '已停用' }}
                        </el-tag>
                    </div>
                    <div class="lab-body">
                        <h3 class="lab-name" :title="lab.name">{{ lab.name }}</h3>
                        <p class="lab-desc">{{ lab.description || '暂无简介' }}</p>
                        <ul class="lab-meta">
                            <li>
                                <el-icon><Location /></el-icon>
                                <span>{{ lab.location || '位置未填写' }}</span>
                            </li>
                            <li>
                                <el-icon><User /></el-icon>
                                <span>可容纳 {{ lab.capacity }} 人</span>
                            </li>
                            <li>
                                <el-icon><Clock /></el-icon>
                                <span>{{ formatOpenTime(lab) }}</span>
                            </li>
                        </ul>
                        <div class="lab-slots">
                            <span class="slot-label">已预约</span>
                            <template v-if="occupiedOf(lab.id).length">
                                <el-tag
                                    v-for="slot in occupiedOf(lab.id).slice(0, 3)"
                                    :key="`${slot.start_time}-${slot.end_time}`"
                                    size="small"
                                    type="warning"
                                    effect="plain"
                                >
                                    {{ slot.equipment_name || '实验室' }} {{ slot.start_time }}-{{ slot.end_time }}
                                </el-tag>
                                <span v-if="occupiedOf(lab.id).length > 3" class="slot-more">
                                    +{{ occupiedOf(lab.id).length - 3 }}
                                </span>
                            </template>
                            <span v-else class="slot-empty">暂无</span>
                        </div>
                        <div class="lab-actions">
                            <el-button type="primary" plain @click="viewEquipments(lab)">设备查看</el-button>
                            <el-button type="primary" @click="handleReserve(lab)">预约</el-button>
                        </div>
                    </div>
                </el-card>
            </div>
            <el-empty v-else-if="!loading" description="暂无开放的实验室" />
        </div>

        <div v-if="total > pageSize" class="pagination">
            <el-pagination
                v-model:current-page="page"
                v-model:page-size="pageSize"
                background
                layout="total, prev, pager, next"
                :page-size="pageSize"
                :total="total"
                @current-change="loadLabs"
            />
        </div>

        <el-dialog
            v-model="reserveDialogVisible"
            title="预约实验室"
            width="520px"
            :close-on-click-modal="false"
            @closed="resetReserveForm"
        >
            <el-form ref="reserveFormRef" :model="reserveForm" :rules="reserveRules" label-width="90px">
                <el-form-item label="实验室">
                    <el-input :model-value="reserveLab?.name" disabled />
                </el-form-item>
                <el-form-item label="预约设备" prop="equipment_id">
                    <el-select
                        v-model="reserveForm.equipment_id"
                        placeholder="可不选，仅预约实验室"
                        clearable
                        filterable
                        style="width: 100%"
                    >
                        <el-option
                            v-for="item in equipmentOptions"
                            :key="item.id"
                            :label="item.specification ? `${item.name}（${item.specification}）` : item.name"
                            :value="item.id"
                        />
                    </el-select>
                </el-form-item>
                <el-form-item v-if="dialogOccupied.length" label="已预约">
                    <div class="dialog-slots">
                        <el-tag
                            v-for="slot in dialogOccupied"
                            :key="`${slot.start_time}-${slot.end_time}`"
                            size="small"
                            type="warning"
                            effect="plain"
                        >
                            {{ slot.equipment_name || '实验室' }} {{ slot.start_time }}-{{ slot.end_time }}
                        </el-tag>
                    </div>
                </el-form-item>
                <el-form-item label="预约日期" prop="date">
                    <el-date-picker
                        v-model="reserveForm.date"
                        type="date"
                        value-format="YYYY-MM-DD"
                        placeholder="请选择日期"
                        :disabled-date="disablePastDate"
                        style="width: 100%"
                    />
                </el-form-item>
                <el-form-item label="开始时间" prop="start_time">
                    <el-time-picker
                        v-model="reserveForm.start_time"
                        format="HH:mm"
                        value-format="HH:mm"
                        placeholder="请选择开始时间"
                        :disabled-hours="disabledHours"
                        :disabled-minutes="disabledMinutes"
                        style="width: 100%"
                    />
                </el-form-item>
                <el-form-item label="结束时间" prop="end_time">
                    <el-time-picker
                        v-model="reserveForm.end_time"
                        format="HH:mm"
                        value-format="HH:mm"
                        placeholder="请选择结束时间"
                        :disabled-hours="disabledHours"
                        :disabled-minutes="disabledMinutes"
                        style="width: 100%"
                    />
                </el-form-item>
                <el-form-item label="备注" prop="remark">
                    <el-input
                        v-model="reserveForm.remark"
                        type="textarea"
                        :rows="2"
                        maxlength="255"
                        show-word-limit
                        placeholder="选填"
                    />
                </el-form-item>
            </el-form>
            <el-alert
                v-if="hasConflict || hasPastTime"
                type="warning"
                :closable="false"
                show-icon
                :title="hasPastTime ? '不能预约当前时间之前的时段，请重新选择时间' : '所选时段与已预约时段冲突，请重新选择时间'"
                class="conflict-alert"
            />
            <template #footer>
                <el-button @click="reserveDialogVisible = false">取消</el-button>
                <el-button
                    type="primary"
                    :loading="reserveSubmitting"
                    :disabled="hasConflict || hasPastTime"
                    @click="submitReservation"
                >
                    提交预约
                </el-button>
            </template>
        </el-dialog>
    </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Clock, Location, OfficeBuilding, User } from '@element-plus/icons-vue'
import { getLabList } from '@/api/lab'
import { getEquipmentList } from '@/api/equ'
import { createReservation, getOccupiedSlots } from '@/api/reservation'
import { resolveAvatarUrl } from '@/utils/avatar'

const router = useRouter()

const padNumber = (value) => String(value).padStart(2, '0')

const todayString = () => {
    const now = new Date()
    return `${now.getFullYear()}-${padNumber(now.getMonth() + 1)}-${padNumber(now.getDate())}`
}

const loading = ref(false)
const labs = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(12)
const searchName = ref('')
const viewDate = ref(todayString())
const occupiedMap = ref({})

const reserveDialogVisible = ref(false)
const reserveSubmitting = ref(false)
const reserveLab = ref(null)
const reserveFormRef = ref()
const equipmentOptions = ref([])
const dialogOccupied = ref([])
const reserveForm = reactive({
    equipment_id: null,
    date: '',
    start_time: '',
    end_time: '',
    remark: ''
})

const disablePastDate = (day) => day.getTime() < Date.now() - 24 * 60 * 60 * 1000

const isToday = computed(() => reserveForm.date === todayString())

const isPastMinute = (hour, minute) => {
    if (!isToday.value) {
        return false
    }
    const now = new Date()
    return hour * 60 + minute <= now.getHours() * 60 + now.getMinutes()
}

const validateEndTime = (rule, value, callback) => {
    if (reserveForm.start_time && value && value <= reserveForm.start_time) {
        callback(new Error('结束时间需晚于开始时间'))
        return
    }
    callback()
}

const reserveRules = {
    date: [{ required: true, message: '请选择预约日期', trigger: 'change' }],
    start_time: [{ required: true, message: '请选择开始时间', trigger: 'change' }],
    end_time: [
        { required: true, message: '请选择结束时间', trigger: 'change' },
        { validator: validateEndTime, trigger: 'change' }
    ]
}

const formatOpenTime = (lab) => {
    if (lab.open_time && lab.close_time) {
        return `${lab.open_time} - ${lab.close_time}`
    }
    return lab.open_time || lab.close_time || '开放时间未填写'
}

const occupiedOf = (labId) => occupiedMap.value[labId] || []

const loadOccupied = async () => {
    const labIds = labs.value.map((lab) => lab.id)
    if (!labIds.length) {
        occupiedMap.value = {}
        return
    }
    try {
        const response = await getOccupiedSlots({
            date: viewDate.value,
            lab_ids: labIds.join(',')
        })
        if (response.code === 200) {
            occupiedMap.value = response.data.slots || {}
        }
    } catch {
        occupiedMap.value = {}
    }
}

const currentResourceSlots = computed(() => {
    if (reserveForm.equipment_id === null || reserveForm.equipment_id === '') {
        return dialogOccupied.value.filter((slot) => slot.equipment_id === null)
    }
    return dialogOccupied.value.filter(
        (slot) => slot.equipment_id === reserveForm.equipment_id
    )
})

const isMinuteBooked = (hour, minute) => {
    const time = `${padNumber(hour)}:${padNumber(minute)}`
    return currentResourceSlots.value.some(
        (slot) => time >= slot.start_time && time < slot.end_time
    )
}

const disabledHours = () => {
    const hours = []
    for (let hour = 0; hour < 24; hour++) {
        let allBooked = true
        for (let minute = 0; minute < 60; minute++) {
            if (!isMinuteBooked(hour, minute) && !isPastMinute(hour, minute)) {
                allBooked = false
                break
            }
        }
        if (allBooked) {
            hours.push(hour)
        }
    }
    return hours
}

const disabledMinutes = (hour) => {
    const minutes = []
    for (let minute = 0; minute < 60; minute++) {
        if (isMinuteBooked(hour, minute) || isPastMinute(hour, minute)) {
            minutes.push(minute)
        }
    }
    return minutes
}

const hasConflict = computed(() => {
    const { start_time: start, end_time: end } = reserveForm
    if (!start || !end || end <= start) {
        return false
    }
    return currentResourceSlots.value.some(
        (slot) => start < slot.end_time && end > slot.start_time
    )
})

const hasPastTime = computed(() => {
    if (!isToday.value || !reserveForm.start_time) {
        return false
    }
    const now = new Date()
    const currentTime = `${padNumber(now.getHours())}:${padNumber(now.getMinutes())}`
    return reserveForm.start_time <= currentTime
})

const loadLabs = async () => {
    loading.value = true
    try {
        const response = await getLabList({
            page: page.value,
            page_size: pageSize.value,
            name: searchName.value.trim() || undefined,
            status: 1
        })
        if (response.code === 200) {
            labs.value = response.data.labs
            total.value = response.data.total
        }
        await loadOccupied()
    } catch {
        // The request interceptor displays the error message.
    } finally {
        loading.value = false
    }
}

const search = () => {
    page.value = 1
    loadLabs()
}

const resetSearch = () => {
    searchName.value = ''
    page.value = 1
    loadLabs()
}

const viewEquipments = (lab) => {
    router.push(`/manager/labs/${lab.id}/equipments`)
}

const handleReserve = async (lab) => {
    reserveLab.value = lab
    Object.assign(reserveForm, {
        equipment_id: null,
        date: viewDate.value,
        start_time: '',
        end_time: '',
        remark: ''
    })
    equipmentOptions.value = []
    dialogOccupied.value = occupiedOf(lab.id)
    reserveDialogVisible.value = true

    loadDialogOccupied()

    try {
        const response = await getEquipmentList({
            page: 1,
            page_size: 200,
            lab_id: lab.id,
            status: 1
        })
        if (response.code === 200) {
            equipmentOptions.value = response.data.equipments
        }
    } catch {
        // The request interceptor displays the error message.
    }
}

const loadDialogOccupied = async () => {
    if (!reserveLab.value || !reserveForm.date) {
        dialogOccupied.value = []
        return
    }
    try {
        const response = await getOccupiedSlots({
            date: reserveForm.date,
            lab_ids: reserveLab.value.id
        })
        if (response.code === 200) {
            dialogOccupied.value = response.data.slots?.[reserveLab.value.id] || []
        }
    } catch {
        dialogOccupied.value = []
    }
}

watch(
    () => reserveForm.date,
    () => {
        if (reserveDialogVisible.value) {
            loadDialogOccupied()
        }
    }
)

const resetReserveForm = () => {
    reserveFormRef.value?.clearValidate()
}

const submitReservation = async () => {
    const valid = await reserveFormRef.value?.validate().catch(() => false)
    if (!valid || !reserveLab.value) {
        return
    }

    reserveSubmitting.value = true
    try {
        await createReservation({
            lab_id: reserveLab.value.id,
            equipment_id: reserveForm.equipment_id || undefined,
            date: reserveForm.date,
            start_time: reserveForm.start_time,
            end_time: reserveForm.end_time,
            remark: reserveForm.remark.trim() || undefined
        })
        ElMessage.success('预约提交成功，等待管理员审核')
        reserveDialogVisible.value = false
        await loadOccupied()
    } catch {
        // The request interceptor displays the error message.
    } finally {
        reserveSubmitting.value = false
    }
}

onMounted(() => {
    loadLabs()
})
</script>

<style scoped>
.lab-square-page {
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

.search-card {
    padding-bottom: 0;
}

.search-form {
    margin-bottom: 0;
}

.lab-grid-wrap {
    min-height: 160px;
}

.lab-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 20px;
}

.lab-card {
    overflow: hidden;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.lab-card:hover {
    transform: translateY(-2px);
}

.lab-cover {
    position: relative;
    height: 150px;
    background-color: #f2f4f7;
}

.lab-cover-img {
    width: 100%;
    height: 100%;
    display: block;
}

.lab-cover-placeholder {
    width: 100%;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 48px;
    color: var(--el-text-color-placeholder);
}

.lab-status {
    position: absolute;
    top: 10px;
    right: 10px;
}

.lab-body {
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 10px;
}

.lab-name {
    margin: 0;
    font-size: 17px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.lab-desc {
    margin: 0;
    min-height: 40px;
    color: var(--el-text-color-secondary);
    font-size: 13px;
    line-height: 1.5;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
}

.lab-meta {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-direction: column;
    gap: 6px;
    color: var(--el-text-color-regular);
    font-size: 13px;
}

.lab-meta li {
    display: flex;
    align-items: center;
    gap: 6px;
    overflow: hidden;
    white-space: nowrap;
    text-overflow: ellipsis;
}

.lab-slots {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px;
    min-height: 24px;
    font-size: 13px;
}

.slot-label {
    color: var(--el-text-color-secondary);
}

.slot-empty {
    color: var(--el-text-color-placeholder);
}

.slot-more {
    color: var(--el-text-color-secondary);
}

.dialog-slots {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
}

.conflict-alert {
    margin-bottom: 4px;
}

.lab-actions {
    display: flex;
    gap: 10px;
    margin-top: 4px;
}

.lab-actions .el-button {
    flex: 1;
    margin-left: 0;
}

.pagination {
    display: flex;
    justify-content: flex-end;
}

@media (max-width: 1400px) {
    .lab-grid {
        grid-template-columns: repeat(3, 1fr);
    }
}

@media (max-width: 1000px) {
    .lab-grid {
        grid-template-columns: repeat(2, 1fr);
    }
}

@media (max-width: 680px) {
    .page-heading {
        align-items: flex-start;
        flex-direction: column;
    }

    .lab-grid {
        grid-template-columns: 1fr;
    }

    .pagination {
        justify-content: flex-start;
        overflow-x: auto;
    }
}
</style>
