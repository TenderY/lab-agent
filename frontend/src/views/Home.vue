<template>
    <div class="home-page" v-loading="loading">
        <section class="welcome-panel">
            <div class="welcome-copy">
                <span class="welcome-eyebrow">LABORATORY WORKSPACE</span>
                <h1>{{ greeting }}，{{ userInfo?.realname || userInfo?.username || '用户' }}</h1>
                <p>
                    {{ isAdmin
                        ? '欢迎回到管理工作台，快速处理预约与实验室事务。'
                        : '欢迎使用智能实验室预约系统，开始规划你的实验时间。' }}
                </p>
                <div class="welcome-meta">
                    <span>{{ todayLabel }}</span>
                    <span class="meta-divider"></span>
                    <span>{{ isAdmin ? '管理员工作台' : '学生工作台' }}</span>
                </div>
            </div>
            <div class="welcome-art" aria-hidden="true">
                <div class="art-orbit orbit-one"></div>
                <div class="art-orbit orbit-two"></div>
                <el-icon><OfficeBuilding /></el-icon>
            </div>
        </section>

        <el-alert
            v-if="loadError"
            title="首页数据暂时无法加载，请检查网络后刷新重试。"
            type="error"
            show-icon
            :closable="false"
            class="load-error"
        />

        <section class="overview-grid" aria-label="数据概览">
            <article class="overview-card">
                <div class="overview-icon icon-blue"><el-icon><Calendar /></el-icon></div>
                <div class="overview-content">
                    <span class="overview-label">我的预约</span>
                    <strong>{{ myReservationCount }}</strong>
                    <small>全部预约记录</small>
                </div>
            </article>
            <article class="overview-card">
                <div class="overview-icon" :class="isAdmin ? 'icon-orange' : 'icon-purple'">
                    <el-icon><Tickets /></el-icon>
                </div>
                <div class="overview-content">
                    <span class="overview-label">{{ isAdmin ? '待处理审批' : '待审核预约' }}</span>
                    <strong>{{ pendingCount }}</strong>
                    <small>{{ isAdmin ? '等待管理员审核' : '等待审核结果' }}</small>
                </div>
                <button
                    v-if="isAdmin && pendingCount > 0"
                    class="overview-action"
                    type="button"
                    @click="navigate('/manager/reservation-manage')"
                >
                    立即处理 <span>›</span>
                </button>
            </article>
            <article class="overview-card">
                <div class="overview-icon icon-green"><el-icon><OfficeBuilding /></el-icon></div>
                <div class="overview-content">
                    <span class="overview-label">开放实验室</span>
                    <strong>{{ openLabCount }}</strong>
                    <small>可浏览并预约</small>
                </div>
            </article>
        </section>

        <section class="home-section">
            <div class="section-heading">
                <div>
                    <h2>快捷入口</h2>
                    <p>常用功能，一键直达</p>
                </div>
            </div>
            <div class="shortcut-grid">
                <button
                    v-for="item in shortcuts"
                    :key="item.title"
                    class="shortcut-card"
                    type="button"
                    @click="navigate(item.path)"
                >
                    <span class="shortcut-icon" :class="item.color">
                        <el-icon><component :is="item.icon" /></el-icon>
                    </span>
                    <span class="shortcut-copy">
                        <strong>{{ item.title }}</strong>
                        <small>{{ item.description }}</small>
                    </span>
                    <span class="shortcut-arrow">›</span>
                </button>
            </div>
        </section>

        <section class="home-section recent-section">
            <div class="section-heading">
                <div>
                    <h2>最近预约</h2>
                    <p>查看你最近提交的预约记录</p>
                </div>
                <el-button text type="primary" @click="navigate('/manager/reservations')">
                    查看全部 <span class="button-arrow">→</span>
                </el-button>
            </div>

            <div v-if="recentReservations.length" class="recent-list">
                <article
                    v-for="reservation in recentReservations"
                    :key="reservation.id"
                    class="recent-item"
                >
                    <div class="recent-date">
                        <strong>{{ reservation.date?.slice(5) || '--' }}</strong>
                        <span>{{ reservation.date?.slice(0, 4) || '' }}</span>
                    </div>
                    <div class="recent-info">
                        <strong>{{ reservation.lab_name || '实验室' }}</strong>
                        <span>
                            {{ reservation.start_time }}–{{ reservation.end_time }}
                            <template v-if="reservation.equipment_name"> · {{ reservation.equipment_name }}</template>
                        </span>
                    </div>
                    <el-tag :type="statusTypes[reservation.status] || 'info'" effect="light">
                        {{ statusLabels[reservation.status] || '未知状态' }}
                    </el-tag>
                </article>
            </div>
            <el-empty v-else description="还没有预约记录" :image-size="72">
                <el-button type="primary" @click="navigate('/manager/labs')">浏览实验室</el-button>
            </el-empty>
        </section>
    </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import {
    Calendar,
    ChatDotRound,
    Monitor,
    OfficeBuilding,
    Tickets,
    User
} from '@element-plus/icons-vue'
import router from '@/router'
import { useUser } from '@/utils/user'
import { getLabList } from '@/api/lab'
import { getMyReservations, getReservationList } from '@/api/reservation'

const { userInfo } = useUser()
const loading = ref(false)
const loadError = ref(false)
const openLabCount = ref(0)
const myReservationCount = ref(0)
const pendingCount = ref(0)
const recentReservations = ref([])

const isAdmin = computed(() => userInfo.value?.role === 'admin')
const greeting = computed(() => {
    const hour = new Date().getHours()
    if (hour < 11) return '早上好'
    if (hour < 14) return '中午好'
    if (hour < 18) return '下午好'
    return '晚上好'
})
const todayLabel = new Date().toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
    weekday: 'long'
})

const statusLabels = {
    0: '待审核',
    1: '已通过',
    2: '已拒绝',
    3: '已取消'
}
const statusTypes = {
    0: 'warning',
    1: 'success',
    2: 'danger',
    3: 'info'
}

const shortcuts = computed(() => {
    const items = [
        {
            title: '实验室列表',
            description: '浏览空间与可预约时段',
            path: '/manager/labs',
            icon: OfficeBuilding,
            color: 'shortcut-blue'
        },
        {
            title: 'AI 智能助手',
            description: '查询设备、规则或预约帮助',
            path: '/manager/ai-chat',
            icon: ChatDotRound,
            color: 'shortcut-purple'
        },
        {
            title: '我的预约',
            description: '查看预约状态和历史记录',
            path: '/manager/reservations',
            icon: Calendar,
            color: 'shortcut-green'
        }
    ]

    if (isAdmin.value) {
        items.push(
            {
                title: '预约审核',
                description: '处理学生提交的预约申请',
                path: '/manager/reservation-manage',
                icon: Tickets,
                color: 'shortcut-orange'
            },
            {
                title: '实验室管理',
                description: '维护实验室信息与开放时间',
                path: '/manager/lab',
                icon: OfficeBuilding,
                color: 'shortcut-blue'
            },
            {
                title: '设备管理',
                description: '维护设备资料与库存状态',
                path: '/manager/equ',
                icon: Monitor,
                color: 'shortcut-purple'
            },
            {
                title: '用户管理',
                description: '查看和维护系统用户',
                path: '/manager/user',
                icon: User,
                color: 'shortcut-gray'
            }
        )
    }

    return items
})

const readTotal = (response) => {
    if (response?.code !== 200 || typeof response.data?.total !== 'number') {
        throw new Error('首页统计数据格式无效')
    }
    return response.data.total
}

const loadDashboard = async () => {
    loading.value = true
    loadError.value = false
    try {
        const pendingRequest = isAdmin.value
            ? getReservationList({ page: 1, page_size: 1, status: 0 })
            : getMyReservations({ page: 1, page_size: 1, status: 0 })

        const [labsResponse, mineResponse, pendingResponse] = await Promise.all([
            getLabList({ page: 1, page_size: 1, status: 1 }),
            getMyReservations({ page: 1, page_size: 3 }),
            pendingRequest
        ])

        openLabCount.value = readTotal(labsResponse)
        myReservationCount.value = readTotal(mineResponse)
        pendingCount.value = readTotal(pendingResponse)
        if (mineResponse?.code !== 200 || !Array.isArray(mineResponse.data?.reservations)) {
            throw new Error('最近预约数据格式无效')
        }
        recentReservations.value = mineResponse.data.reservations
    } catch (error) {
        console.error('加载首页概览失败:', error)
        loadError.value = true
    } finally {
        loading.value = false
    }
}

const navigate = (path) => router.push(path)

onMounted(loadDashboard)
</script>

<style scoped>
.home-page {
    --ink: #203047;
    --muted: #8290a3;
    display: flex;
    flex-direction: column;
    gap: 24px;
    max-width: 1280px;
    margin: 0 auto;
    padding-bottom: 24px;
}

.welcome-panel {
    position: relative;
    display: flex;
    min-height: 220px;
    align-items: center;
    justify-content: space-between;
    overflow: hidden;
    padding: 34px 42px;
    border-radius: 20px;
    color: #fff;
    background: linear-gradient(115deg, #173f70 0%, #21639a 56%, #2889a0 100%);
    box-shadow: 0 16px 36px rgb(34 91 135 / 16%);
}

.welcome-panel::after {
    position: absolute;
    right: 16%;
    bottom: -180px;
    width: 420px;
    height: 300px;
    border: 1px solid rgb(255 255 255 / 12%);
    border-radius: 50%;
    content: '';
    transform: rotate(-24deg);
}

.welcome-copy {
    position: relative;
    z-index: 1;
}

.welcome-eyebrow {
    color: rgb(224 242 255 / 78%);
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 2px;
}

.welcome-copy h1 {
    margin: 12px 0 10px;
    font-size: clamp(24px, 3vw, 34px);
    font-weight: 650;
    letter-spacing: 0.3px;
}

.welcome-copy p {
    color: rgb(238 247 255 / 82%);
    font-size: 15px;
}

.welcome-meta {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-top: 24px;
    color: rgb(235 246 255 / 76%);
    font-size: 13px;
}

.meta-divider {
    width: 4px;
    height: 4px;
    border-radius: 50%;
    background: #8fe0dc;
}

.welcome-art {
    position: relative;
    display: grid;
    width: 180px;
    height: 150px;
    flex: 0 0 180px;
    place-items: center;
    margin-right: 28px;
    color: rgb(235 251 255 / 94%);
}

.welcome-art > .el-icon {
    z-index: 1;
    font-size: 82px;
    filter: drop-shadow(0 10px 18px rgb(7 42 79 / 26%));
}

.art-orbit {
    position: absolute;
    border: 1px solid rgb(212 247 255 / 24%);
    border-radius: 50%;
    transform: rotate(-22deg);
}

.orbit-one {
    width: 172px;
    height: 72px;
}

.orbit-two {
    width: 128px;
    height: 122px;
    transform: rotate(38deg);
}

.load-error {
    margin-top: -8px;
}

.overview-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 16px;
}

.overview-card {
    position: relative;
    display: flex;
    min-height: 124px;
    align-items: center;
    gap: 16px;
    padding: 22px;
    border: 1px solid #edf1f5;
    border-radius: 16px;
    background: #fff;
    box-shadow: 0 5px 18px rgb(31 56 82 / 4%);
}

.overview-icon {
    display: grid;
    width: 52px;
    height: 52px;
    flex: 0 0 52px;
    place-items: center;
    border-radius: 15px;
    font-size: 23px;
}

.icon-blue {
    color: #3478c8;
    background: #eaf3ff;
}

.icon-purple {
    color: #8062ce;
    background: #f1edff;
}

.icon-orange {
    color: #d78a28;
    background: #fff4e5;
}

.icon-green {
    color: #2f9b72;
    background: #e9f8f1;
}

.overview-content {
    display: flex;
    min-width: 0;
    flex-direction: column;
}

.overview-label {
    color: #64748b;
    font-size: 13px;
}

.overview-card strong {
    margin-top: 4px;
    color: var(--ink);
    font-size: 27px;
    line-height: 1.15;
}

.overview-card small {
    margin-top: 4px;
    color: #9aa6b5;
    font-size: 12px;
}

.overview-action {
    position: absolute;
    right: 18px;
    top: 17px;
    padding: 0;
    border: 0;
    color: #ca8126;
    background: transparent;
    cursor: pointer;
    font-size: 12px;
}

.overview-action span {
    margin-left: 3px;
    font-size: 17px;
    vertical-align: -1px;
}

.home-section {
    padding: 22px;
    border: 1px solid #edf1f5;
    border-radius: 16px;
    background: #fff;
    box-shadow: 0 5px 18px rgb(31 56 82 / 4%);
}

.section-heading {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 18px;
}

.section-heading h2 {
    color: var(--ink);
    font-size: 18px;
    font-weight: 650;
}

.section-heading p {
    margin-top: 5px;
    color: var(--muted);
    font-size: 13px;
}

.button-arrow {
    margin-left: 4px;
    font-size: 16px;
}

.shortcut-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 12px;
}

.shortcut-card {
    display: flex;
    min-width: 0;
    align-items: center;
    gap: 12px;
    padding: 16px;
    border: 1px solid #edf1f5;
    border-radius: 13px;
    background: #fff;
    cursor: pointer;
    text-align: left;
    transition: border-color 0.18s ease, box-shadow 0.18s ease, transform 0.18s ease;
}

.shortcut-card:hover {
    border-color: #b8d5f2;
    box-shadow: 0 8px 18px rgb(40 91 140 / 8%);
    transform: translateY(-2px);
}

.shortcut-icon {
    display: grid;
    width: 44px;
    height: 44px;
    flex: 0 0 44px;
    place-items: center;
    border-radius: 12px;
    font-size: 20px;
}

.shortcut-blue {
    color: #3478c8;
    background: #eaf3ff;
}

.shortcut-purple {
    color: #8062ce;
    background: #f1edff;
}

.shortcut-green {
    color: #2f9b72;
    background: #e9f8f1;
}

.shortcut-orange {
    color: #d78a28;
    background: #fff4e5;
}

.shortcut-gray {
    color: #64748b;
    background: #eef2f6;
}

.shortcut-copy {
    display: flex;
    min-width: 0;
    flex: 1;
    flex-direction: column;
    gap: 5px;
}

.shortcut-copy strong {
    overflow: hidden;
    color: #314259;
    font-size: 14px;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.shortcut-copy small {
    overflow: hidden;
    color: #8b98a9;
    font-size: 12px;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.shortcut-arrow {
    color: #a7b2c0;
    font-size: 23px;
}

.recent-section {
    min-height: 210px;
}

.recent-list {
    display: flex;
    flex-direction: column;
}

.recent-item {
    display: flex;
    min-height: 72px;
    align-items: center;
    gap: 16px;
    border-top: 1px solid #f0f3f6;
}

.recent-date {
    display: flex;
    width: 64px;
    flex: 0 0 64px;
    flex-direction: column;
    gap: 3px;
    color: #718198;
    text-align: center;
}

.recent-date strong {
    color: #315a82;
    font-size: 17px;
}

.recent-date span {
    font-size: 11px;
}

.recent-info {
    display: flex;
    min-width: 0;
    flex: 1;
    flex-direction: column;
    gap: 6px;
}

.recent-info strong {
    overflow: hidden;
    color: #33445b;
    font-size: 14px;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.recent-info span {
    overflow: hidden;
    color: #8996a7;
    font-size: 12px;
    text-overflow: ellipsis;
    white-space: nowrap;
}

@media (max-width: 900px) {
    .overview-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }

    .shortcut-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }
}

@media (max-width: 600px) {
    .home-page {
        gap: 16px;
    }

    .welcome-panel {
        min-height: 190px;
        padding: 26px 22px;
    }

    .welcome-art {
        position: absolute;
        right: -54px;
        bottom: -12px;
        width: 130px;
        height: 120px;
        opacity: 0.35;
    }

    .welcome-art > .el-icon {
        font-size: 68px;
    }

    .overview-grid,
    .shortcut-grid {
        grid-template-columns: 1fr;
        gap: 10px;
    }

    .overview-card {
        min-height: 104px;
        padding: 16px;
    }

    .home-section {
        padding: 18px 14px;
    }

    .section-heading {
        gap: 8px;
    }
}
</style>
