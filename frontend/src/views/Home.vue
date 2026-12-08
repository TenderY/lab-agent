<template>
    <div>
        欢迎您：{{ userInfo?.username }}，您是 {{ userInfo?.role === 'admin' ? '管理员' : '普通用户' }}。
    </div>
</template>

<script setup>
import { Menu as IconMenu, House, Setting, User } from '@element-plus/icons-vue'
import { useUser } from '@/utils/user'

const { userInfo } = useUser()

</script>

<style scoped></style>