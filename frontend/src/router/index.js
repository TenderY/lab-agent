import { createRouter, createWebHistory } from 'vue-router'
import { getToken, getUserInfo } from '@/utils/auth'


const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', redirect: '/manager/home' },
    { path: '/login', name: 'Login', component: () => import('@/views/Login.vue') },
    { path: '/register', name: 'Register', component: () => import('@/views/Register.vue') },
    {
      path: '/manager',
      name: 'Layout',
      component: () => import('@/layouts/Layout.vue'),
      children: [
        { path: 'home', name: 'Home', component: () => import('@/views/Home.vue') },
        { path: 'labs', name: 'LabSquare', component: () => import('@/views/student/LabSquare.vue') },
        { path: 'labs/:labId/equipments', name: 'LabEquipments', component: () => import('@/views/student/LabEquipment.vue') },
        { path: 'reservations', name: 'MyReservations', component: () => import('@/views/student/MyReservations.vue') },
        { path: 'reservation-manage', name: 'ReservationManage', component: () => import('@/views/ReservationManage.vue'), meta: { adminOnly: true } },
        { path: 'lab', name: 'Lab', component: () => import('@/views/Lab.vue'), meta: { adminOnly: true } },
        { path: 'info', name: 'Info', component: () => import('@/views/user/Info.vue') },
        { path: 'equ', name: 'Equ', component: () => import('@/views/Equ.vue'), meta: { adminOnly: true } },
        { path: 'user', name: 'UserList', component: () => import('@/views/user/UserList.vue'), meta: { adminOnly: true } },
        { path: 'password', name: 'Password', component: () => import('@/views/user/Password.vue') },
        { path: 'ai-chat', name: 'AIChat', component: () => import('@/views/AIChat.vue') },

      ]
    }
  ],
})

//路由守卫
router.beforeEach((to, from) => {
  const token = getToken();
  if(to.path === '/login' || to.path === '/register') {
    return token ? '/manager/home' : true;
  }
  if (!token) {
    return '/login';
  }
  if (to.meta.adminOnly && getUserInfo()?.role !== 'admin') {
    return '/manager/labs';
  }
  return true;
})

export default router
