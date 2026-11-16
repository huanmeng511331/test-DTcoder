<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { currentRole, ROLES } from './store/role'

const route = useRoute()
const activeMenu = computed(() => (route.path.startsWith('/dashboard') ? '/dashboard' : '/'))
</script>

<template>
  <el-container class="layout">
    <el-header class="header">
      <div class="brand">HSE 隐患上报与闭环</div>
      <div class="role-bar">
        <span class="role-label">当前角色（演示模拟）：</span>
        <el-select v-model="currentRole" size="small" style="width: 150px">
          <el-option v-for="role in ROLES" :key="role" :label="role" :value="role" />
        </el-select>
      </div>
    </el-header>
    <el-container class="body">
      <el-aside width="180px" class="aside">
        <el-menu :default-active="activeMenu" router>
          <el-menu-item index="/">隐患台账</el-menu-item>
          <el-menu-item index="/dashboard">统计看板</el-menu-item>
        </el-menu>
      </el-aside>
      <el-main class="main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<style>
* {
  margin: 0;
  padding: 0;
}

html,
body,
#app {
  height: 100%;
}

.layout {
  height: 100%;
}

.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: #1f2d3d;
  color: #fff;
}

.brand {
  font-size: 18px;
  font-weight: 600;
  letter-spacing: 1px;
}

.role-bar {
  display: flex;
  align-items: center;
  gap: 8px;
}

.role-label {
  font-size: 13px;
  color: #c0c4cc;
}

.body {
  height: calc(100% - 60px);
}

.aside {
  border-right: 1px solid #e6e6e6;
}

.main {
  background: #f5f7fa;
}
</style>

