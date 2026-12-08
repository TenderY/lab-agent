<template>
    <div class="lab-equipment-page">
        <el-button link class="back-btn" @click="goBack">
            <el-icon><ArrowLeft /></el-icon>
            返回实验室列表
        </el-button>

        <el-card v-loading="labLoading" shadow="never" class="lab-intro">
            <div class="intro-cover">
                <el-image
                    v-if="lab?.img"
                    :src="resolveAvatarUrl(lab.img)"
                    fit="cover"
                    class="intro-cover-img"
                />
                <div v-else class="intro-cover-placeholder">
                    <el-icon><OfficeBuilding /></el-icon>
                </div>
            </div>
            <div class="intro-content">
                <div class="intro-title">
                    <h2>{{ lab?.name || '实验室详情' }}</h2>
                    <el-tag v-if="lab" :type="lab.status === 1 ? 'success' : 'error'">
                        {{ lab.status === 1 ? '开放中' : '已停用' }}
                    </el-tag>
                </div>
                <p class="intro-desc">{{ lab?.description || '暂无实验室简介' }}</p>
                <ul class="intro-meta">
                    <li>
                        <el-icon><Location /></el-icon>
                        <span>{{ lab?.location || '位置未填写' }}</span>
                    </li>
                    <li>
                        <el-icon><User /></el-icon>
                        <span>可容纳 {{ lab?.capacity ?? 0 }} 人</span>
                    </li>
                    <li>
                        <el-icon><Clock /></el-icon>
                        <span>{{ formatOpenTime(lab) }}</span>
                    </li>
                    <li>
                        <el-icon><Box /></el-icon>
                        <span>设备 {{ total }} 台</span>
                    </li>
                </ul>
            </div>
        </el-card>

        <el-card shadow="never">
            <template #header>
                <div class="section-header">
                    <span class="section-title">设备列表</span>
                    <el-tag type="info">共 {{ total }} 台</el-tag>
                </div>
            </template>

            <div v-loading="equLoading" class="equ-list">
                <div v-for="item in equipments" :key="item.id" class="equ-item">
                    <div class="equ-thumb">
                        <el-image
                            v-if="item.img"
                            :src="resolveAvatarUrl(item.img)"
                            fit="cover"
                            class="equ-thumb-img"
                            :preview-src-list="[resolveAvatarUrl(item.img)]"
                            preview-teleported
                        />
                        <div v-else class="equ-thumb-placeholder">
                            <el-icon><Box /></el-icon>
                        </div>
                    </div>
                    <div class="equ-info">
                        <div class="equ-name">
                            {{ item.name }}
                            <el-tag size="small" :type="item.status === 1 ? 'success' : 'info'">
                                {{ item.status === 1 ? '可用' : '停用' }}
                            </el-tag>
                        </div>
                        <div class="equ-sub">规格：{{ item.specification || '暂无' }}</div>
                        <div class="equ-desc">{{ item.description || '暂无设备描述' }}</div>
                    </div>
                    <div class="equ-quantity">
                        <span class="equ-quantity-label">数量</span>
                        <span class="equ-quantity-value">{{ item.quantity ?? 1 }}</span>
                    </div>
                </div>
            </div>

            <el-empty v-if="!equLoading && !equipments.length" description="该实验室暂无设备" />

            <div v-if="total > pageSize" class="pagination">
                <el-pagination
                    v-model:current-page="page"
                    v-model:page-size="pageSize"
                    background
                    layout="total, prev, pager, next"
                    :page-size="pageSize"
                    :total="total"
                    @current-change="loadEquipments"
                />
            </div>
        </el-card>
    </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ArrowLeft, Box, Clock, Location, OfficeBuilding, User } from '@element-plus/icons-vue'
import { getLabDetail } from '@/api/lab'
import { getEquipmentList } from '@/api/equ'
import { resolveAvatarUrl } from '@/utils/avatar'

const route = useRoute()
const router = useRouter()

const labId = Number(route.params.labId)

const labLoading = ref(false)
const equLoading = ref(false)
const lab = ref(null)
const equipments = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(10)

const formatOpenTime = (labInfo) => {
    if (!labInfo) {
        return '开放时间未填写'
    }
    if (labInfo.open_time && labInfo.close_time) {
        return `${labInfo.open_time} - ${labInfo.close_time}`
    }
    return labInfo.open_time || labInfo.close_time || '开放时间未填写'
}

const loadLab = async () => {
    labLoading.value = true
    try {
        const response = await getLabDetail(labId)
        if (response.code === 200) {
            lab.value = response.data
        }
    } catch {
        // The request interceptor displays the error message.
    } finally {
        labLoading.value = false
    }
}

const loadEquipments = async () => {
    equLoading.value = true
    try {
        const response = await getEquipmentList({
            page: page.value,
            page_size: pageSize.value,
            lab_id: labId
        })
        if (response.code === 200) {
            equipments.value = response.data.equipments
            total.value = response.data.total
        }
    } catch {
        // The request interceptor displays the error message.
    } finally {
        equLoading.value = false
    }
}

const goBack = () => {
    router.push('/manager/labs')
}

onMounted(() => {
    loadLab()
    loadEquipments()
})
</script>

<style scoped>
.lab-equipment-page {
    display: flex;
    flex-direction: column;
    gap: 20px;
}

.back-btn {
    align-self: flex-start;
}

.lab-intro {
    overflow: hidden;
}

.lab-intro :deep(.el-card__body) {
    display: flex;
    gap: 20px;
    padding: 20px;
}

.intro-cover {
    flex: 0 0 240px;
    height: 160px;
    border-radius: 8px;
    overflow: hidden;
    background-color: #f2f4f7;
}

.intro-cover-img {
    width: 100%;
    height: 100%;
    display: block;
}

.intro-cover-placeholder {
    width: 100%;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 48px;
    color: var(--el-text-color-placeholder);
}

.intro-content {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 10px;
}

.intro-title {
    display: flex;
    align-items: center;
    gap: 12px;
}

.intro-title h2 {
    margin: 0;
    font-size: 20px;
}

.intro-desc {
    margin: 0;
    color: var(--el-text-color-secondary);
    line-height: 1.6;
}

.intro-meta {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-wrap: wrap;
    gap: 10px 28px;
    color: var(--el-text-color-regular);
    font-size: 14px;
}

.intro-meta li {
    display: flex;
    align-items: center;
    gap: 6px;
}

.section-header {
    display: flex;
    align-items: center;
    gap: 12px;
}

.section-title {
    font-size: 16px;
    font-weight: 600;
}

.equ-list {
    display: flex;
    flex-direction: column;
    gap: 12px;
    min-height: 80px;
}

.equ-item {
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 14px;
    border: 1px solid var(--el-border-color-lighter);
    border-radius: 8px;
    transition: box-shadow 0.2s ease, border-color 0.2s ease;
}

.equ-item:hover {
    border-color: var(--el-color-primary-light-5);
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

.equ-thumb {
    flex: 0 0 64px;
    width: 64px;
    height: 64px;
    border-radius: 6px;
    overflow: hidden;
    background-color: #f2f4f7;
}

.equ-thumb-img {
    width: 100%;
    height: 100%;
    display: block;
}

.equ-thumb-placeholder {
    width: 100%;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 24px;
    color: var(--el-text-color-placeholder);
}

.equ-info {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 4px;
}

.equ-name {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 15px;
    font-weight: 600;
}

.equ-sub {
    font-size: 13px;
    color: var(--el-text-color-regular);
}

.equ-desc {
    font-size: 13px;
    color: var(--el-text-color-secondary);
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.equ-quantity {
    flex: 0 0 auto;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 2px;
    padding-left: 16px;
    border-left: 1px dashed var(--el-border-color);
}

.equ-quantity-label {
    font-size: 12px;
    color: var(--el-text-color-secondary);
}

.equ-quantity-value {
    font-size: 20px;
    font-weight: 700;
    color: var(--el-color-primary);
}

.pagination {
    display: flex;
    justify-content: flex-end;
    margin-top: 20px;
}

@media (max-width: 900px) {
    .lab-intro :deep(.el-card__body) {
        flex-direction: column;
    }

    .intro-cover {
        flex: none;
        width: 100%;
    }

    .equ-desc {
        white-space: normal;
    }

    .pagination {
        justify-content: flex-start;
        overflow-x: auto;
    }
}
</style>
