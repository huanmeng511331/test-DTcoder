import { createRouter, createWebHistory } from 'vue-router'
import DashboardView from '../views/DashboardView.vue'
import HazardDetailView from '../views/HazardDetailView.vue'
import HazardListView from '../views/HazardListView.vue'

// 路由：/ 台账默认首页、/hazards/:id 详情、/dashboard 看板（系分 4.2.3）
const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', name: 'hazard-list', component: HazardListView, meta: { title: '隐患台账' } },
    { path: '/hazards/:id', name: 'hazard-detail', component: HazardDetailView, meta: { title: '隐患详情' } },
    { path: '/dashboard', name: 'dashboard', component: DashboardView, meta: { title: '统计看板' } },
  ],
})

router.afterEach((to) => {
  document.title = to.meta.title ? `${to.meta.title} · HSE 隐患上报与闭环` : 'HSE 隐患上报与闭环'
})

export default router

