<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { useRouter } from 'vue-router'
import { extractError, listHazards } from '../api/hazard'
import { LEVEL_OPTIONS, LEVEL_TAG, STATUS_OPTIONS, STATUS_TAG, TYPE_OPTIONS } from '../constants'
import ReportDialog from '../components/ReportDialog.vue'

const router = useRouter()
const loading = ref(false)
const items = ref([])
const total = ref(0)
const reportVisible = ref(false)

const query = reactive({
  page: 1,
  page_size: 10,
  status: null,
  hazard_level: null,
  hazard_type: null,
  keyword: '',
})

async function fetchData() {
  loading.value = true
  try {
    const { data } = await listHazards({
      page: query.page,
      page_size: query.page_size,
      status: query.status || undefined,
      hazard_level: query.hazard_level || undefined,
      hazard_type: query.hazard_type || undefined,
      keyword: query.keyword || undefined,
    })
    items.value = data.items
    total.value = data.total
  } catch (err) {
    ElMessage.error(`加载失败：${extractError(err)}`)
  } finally {
    loading.value = false
  }
}

function onSearch() {
  query.page = 1
  fetchData()
}

function onReset() {
  query.status = null
  query.hazard_level = null
  query.hazard_type = null
  query.keyword = ''
  onSearch()
}

function onReported() {
  fetchData()
}

function goDetail(row) {
  router.push(`/hazards/${row.id}`)
}

onMounted(fetchData)
</script>

<template>
  <div>
    <el-card shadow="never" class="filter-card">
      <el-form inline @submit.prevent>
        <el-form-item label="状态">
          <el-select v-model="query.status" clearable placeholder="全部" style="width: 120px">
            <el-option v-for="item in STATUS_OPTIONS" :key="item" :label="item" :value="item" />
          </el-select>
        </el-form-item>
        <el-form-item label="等级">
          <el-select v-model="query.hazard_level" clearable placeholder="全部" style="width: 120px">
            <el-option v-for="item in LEVEL_OPTIONS" :key="item" :label="item" :value="item" />
          </el-select>
        </el-form-item>
        <el-form-item label="类型">
          <el-select v-model="query.hazard_type" clearable placeholder="全部" style="width: 130px">
            <el-option v-for="item in TYPE_OPTIONS" :key="item" :label="item" :value="item" />
          </el-select>
        </el-form-item>
        <el-form-item label="关键字">
          <el-input
            v-model="query.keyword"
            clearable
            placeholder="编号 / 位置 / 描述"
            style="width: 200px"
            @keyup.enter="onSearch"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="onSearch">查询</el-button>
          <el-button @click="onReset">重置</el-button>
        </el-form-item>
        <el-form-item class="report-item">
          <el-button type="success" @click="reportVisible = true">+ 新增上报</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card shadow="never">
      <el-table v-loading="loading" :data="items" border>
        <el-table-column prop="hazard_no" label="编号" width="150" />
        <el-table-column prop="hazard_type" label="类型" width="100" />
        <el-table-column label="等级" width="80" align="center">
          <template #default="{ row }">
            <el-tag :type="LEVEL_TAG[row.hazard_level]" size="small">{{ row.hazard_level }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="location" label="位置" min-width="160" show-overflow-tooltip />
        <el-table-column prop="reporter" label="上报人" width="80" />
        <el-table-column label="责任人" width="80">
          <template #default="{ row }">{{ row.owner || '—' }}</template>
        </el-table-column>
        <el-table-column label="整改期限" width="150" align="center">
          <template #default="{ row }">
            <span :class="{ overdue: row.overdue }">{{ row.due_date }}</span>
            <el-tag v-if="row.overdue" type="danger" size="small" class="overdue-tag">超期</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="90" align="center">
          <template #default="{ row }">
            <el-tag :type="STATUS_TAG[row.status]" size="small">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="上报时间" width="160" />
        <el-table-column label="操作" width="80" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" size="small" @click="goDetail(row)">查看</el-button>
          </template>
        </el-table-column>
        <template #empty>
          <el-empty description="暂无隐患数据" :image-size="80" />
        </template>
      </el-table>
      <el-pagination
        v-model:current-page="query.page"
        v-model:page-size="query.page_size"
        class="pager"
        background
        layout="total, prev, pager, next, sizes"
        :total="total"
        :page-sizes="[10, 20, 50]"
        @current-change="fetchData"
        @size-change="onSearch"
      />
    </el-card>

    <ReportDialog v-model="reportVisible" @success="onReported" />
  </div>
</template>

<style scoped>
.filter-card {
  margin-bottom: 14px;
}

.report-item {
  float: right;
}

.pager {
  margin-top: 14px;
  justify-content: flex-end;
}

.overdue {
  color: #f56c6c;
  font-weight: 600;
}

.overdue-tag {
  margin-left: 6px;
}
</style>

