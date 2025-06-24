// src/router/index.js
import { createRouter, createWebHistory } from 'vue-router';
import DashboardView from '../views/DashboardView.vue';
import LoginView from '../views/LoginView.vue';
import CommandView from '../views/CommandView.vue';
import { isLoggedIn } from '../store.js';

const routes = [
  {
    path: '/',
    name: 'Dashboard',
    component: DashboardView,
    meta: { requiresAuth: true } // 이 경로는 인증이 필요함을 명시
  },
  {
    path: '/login',
    name: 'Login',
    component: LoginView
  },
  {
    path: '/logs',
    name: 'Logs',
    // 이 페이지는 사용자가 실제로 /logs 경로에 접속했을 때만 코드를 불러옵니다 (성능 최적화 기법).
    component: () => import('../views/LogView.vue'),
    meta: { requiresAuth: true } // 로그 페이지 역시 인증이 필요합니다.
  },
  {
    path: '/command',
    name: 'Command',
    component: CommandView, // 일반 import 사용
    meta: { requiresAuth: true } // 이 페이지 역시 인증이 필요합니다.
  },
  {
  path: '/settings',
  name: 'Settings',
  component: () => import('../views/SettingsView.vue'),
  meta: { requiresAuth: true }
}
];

const router = createRouter({
  history: createWebHistory(),
  routes
});

// 프론트엔드 문지기 (Navigation Guard)
router.beforeEach((to, from, next) => {
  // 가려는 페이지가 인증이 필요한데,
  if (to.meta.requiresAuth && !isLoggedIn.value) {
    // 로그인이 안 되어 있다면 로그인 페이지로 보냄
    next('/login');
  } else {
    // 그 외의 경우는 그냥 통과
    next();
  }
});

export default router;