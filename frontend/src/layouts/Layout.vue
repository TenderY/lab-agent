<template>
    <div>
        <el-container style="min-height: 100vh">
            <el-header style="
                display: flex;
                align-items: center;
                border-bottom: 1px solid #ddd;
                background-color: #fff;
        ">
                <div style="flex: 1; display: flex; align-items: center; font-size: 24px; font-weight: bold">
                    <img style="width: 40px" src="@/assets/imgs/logo.png" alt="" />
                    <div style="margin-left: 5px">智能实验室预约系统</div>
                </div>

                <div>
                    <el-dropdown>
                        <div style="display: flex; align-items: center">
                            <img :src="avatarSrc" alt="头像" class="header-avatar" />
                            <div style="margin-left: 3px">{{ displayName }}</div>
                        </div>
                        <template #dropdown>
                            <el-dropdown-menu>
                                <el-dropdown-item @click="router.push('/manager/info')">个人信息</el-dropdown-item>
                                <el-dropdown-item @click="router.push('/manager/password')">修改密码</el-dropdown-item>
                                <el-dropdown-item @click="handleLogout">退出登录</el-dropdown-item>
                            </el-dropdown-menu>
                        </template>
                    </el-dropdown>
                </div>
            </el-header>
            <el-container>
                <el-aside width="220px">
                    <el-menu router style="height: 100%" default-active="/manager/home">
                        <el-menu-item index="/manager/home">
                            <el-icon><icon-menu /></el-icon>
                            <span>系统首页</span>
                        </el-menu-item>

                        <el-menu-item index="/manager/ai-chat">
                            <el-icon><ChatDotRound /></el-icon>
                            <span>AI智能助手</span>
                        </el-menu-item>

                        <el-menu-item index="/manager/labs">
                            <el-icon>
                                <OfficeBuilding />
                            </el-icon>
                            <span>实验室列表</span>
                        </el-menu-item>

                        <el-menu-item index="/manager/reservations">
                            <el-icon>
                                <Calendar />
                            </el-icon>
                            <span>我的预约</span>
                        </el-menu-item>

                        <el-menu-item v-if="userInfo?.role === 'admin'" index="/manager/lab">
                            <el-icon>
                                <House />
                            </el-icon>
                            <span>实验室管理</span>
                        </el-menu-item>

                        <el-menu-item v-if="userInfo?.role === 'admin'" index="/manager/equ">
                            <el-icon>
                                <Setting />
                            </el-icon>
                            <span>设备列表管理</span>
                        </el-menu-item>

                        <el-menu-item v-if="userInfo?.role === 'admin'" index="/manager/reservation-manage">
                            <el-icon>
                                <Tickets />
                            </el-icon>
                            <span>预约管理</span>
                        </el-menu-item>

                        <el-menu-item v-if="userInfo?.role === 'admin'" index="/manager/user">
                            <el-icon>
                                <User />
                            </el-icon>
                            <span>用户管理</span>
                        </el-menu-item>

                    </el-menu>
                </el-aside>
                <el-main>
                    <router-view />
                </el-main>
            </el-container>
        </el-container>
    </div>
</template>

<script setup>
import { computed } from 'vue'
import { Calendar, Menu as IconMenu, House, OfficeBuilding, Setting, Tickets, User, ChatDotRound } from '@element-plus/icons-vue'
import router from '@/router'
import { logout } from '@/utils/auth'
import { useUser } from '@/utils/user'
import { resolveAvatarUrl } from '@/utils/avatar'
import defaultAvatar from '@/assets/imgs/logo.png'

const { userInfo } = useUser()

const avatarSrc = computed(() => resolveAvatarUrl(userInfo.value?.avatar) || defaultAvatar)

const displayName = computed(() => userInfo.value?.realname || userInfo.value?.username || '未登录')

const handleLogout = () => {
    logout()
    router.push('/login')
}

</script>

<style scoped>
.header-avatar {
    width: 30px;
    height: 30px;
    border-radius: 50%;
    object-fit: cover;
}
</style>