<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { acceptHazard, assignHazard, extractError, getHazard, submitRectification } from '../api/hazard'
import { ACTION_COLOR, DEMO_PERSONS, LEVEL_TAG, STATUS_TAG, todayStr } from '../constants'
import { currentRole, operatorFor } from '../store/role'

const route = useRoute()
const router = useRouter()

const loading = ref(false)
const hazard = ref(null)
const flowRecords = ref([])
const stateConflict = ref(false)

// 操作区随「角色×状态」显隐（F10 / 系分 4.2.3 图 3-4 四形态）
const showAssign = computed(
  () => hazard.value?.status === '待审核' && currentRole.value === '安全管理人员',
)
const showRectify = computed(
  () => hazard.value?.status === '整改中' && currentRole.value === '责任人',
)
const showAcceptance = computed(
  () => hazard.value?.status === '待验收' && currentRole.value === '安全管理人员',
)
const actionHint = computed(() => {
  const status = hazard.value?.status
  if (status === '待审核') return '待安全管理人员审核分派'
  if (status === '整改中') return '待责任人提交整改（请切换角色为「责任人」）'
  if (status === '待验收') return '待安全管理人员验收（请切换角色为「安全管理人员」）'
  if (status === '已关闭') return '该隐患已关闭'
  return '当前角色无可用操作'
})

const assignForm = reactive({ owner: '', due_date: '', comment: '' })
const rectifyForm = reactive({ measure: '', result: '' })
const acceptForm = reactive({ accepted: true, comment: '' })
const assignRef = ref()
const rectifyRef = ref()
const acceptRef = ref()
const submitting = ref(false)

const assignRules = {
  owner: [{ required: true, message: '请选择责任人', trigger: 'change' }],
  due_date: [{ required: true, message: '请选择整改期限', trigger: 'change' }],
}
const rectifyRules = {
  measure: [{ required: true, message: '请输入整改措施', trigger: 'blur' }],
  result: [{ required: true, message: '请输入整改结果', trigger: 'blur' }],
}
const acceptRules = {
  accepted: [{ required: true, message: '请选择验收结论', trigger: 'change' }],
}

function disabledDate(date) {
  return date.getTime() < new Date(todayStr()).getTime()
}

async function fetchDetail() {
  loading.value = true
  stateConflict.value = false
  try {
    const { data } = await getHazard(route.params.id)
    hazard.value = data
    flowRecords.value = data.flow_records || []
    if (data.status === '待审核') {
      assignForm.owner = ''
      assignForm.due_date = data.due_date
      assignForm.comment = ''
    }
  } catch (err) {
    if (err?.response?.status === 404) {
      ElMessage.error('隐患不存在')
      router.replace('/')
    } else {
      ElMessage.error(`加载失败：${extractError(err)}`)
    }
  } finally {
    loading.value = false
  }
}

function handleActionError(err) {
  if (err?.response?.status === 409) {
    stateConflict.value = true
    ElMessage.error('当前状态已变化，请刷新后重试')
  } else {
    ElMessage.error(`操作失败：${extractError(err)}`)
  }
}

async function onAssign() {
  try {
    await assignRef.value.validate()
  } catch {
    return
  }
  submitting.value = true
  try {
    await assignHazard(hazard.value.id, {
      owner: assignForm.owner,
      due_date: assignForm.due_date || undefined,
      comment: assignForm.comment || undefined,
      operator: operatorFor(hazard.value),
    })
    ElMessage.success('分派成功')
    await fetchDetail()
  } catch (err) {
    handleActionError(err)
  } finally {
    submitting.value = false
  }
}

async function onRectify() {
  try {
    await rectifyRef.value.validate()
  } catch {
    return
  }
  submitting.value = true
  try {
    await submitRectification(hazard.value.id, {
      measure: rectifyForm.measure,
      result: rectifyForm.result,
      operator: operatorFor(hazard.value),
    })
    ElMessage.success('整改已提交')
    await fetchDetail()
  } catch (err) {
    handleActionError(err)
  } finally {
    submitting.value = false
  }
}

async function onAccept() {
  try {
    await acceptRef.value.validate()
  } catch {
    return
  }
  submitting.value = true
  try {
    await acceptHazard(hazard.value.id, {
      accepted: acceptForm.accepted,
      comment: acceptForm.comment || undefined,
      operator: operatorFor(hazard.value),
    })
    ElMessage.success(acceptForm.accepted ? '验收通过，隐患已关闭' : '已退回整改')
    await fetchDetail()
  } catch (err) {
    handleActionError(err)
  } finally {
    submitting.value = false
  }
}

function goBack() {
  router.push('/')
}

onMounted(fetchDetail)
</script>

<template>
  <div v-loading="loading">
    <el-page-header class="page-header" @back="goBack">
      <template #content>
        <span class="header-title">隐患详情</span>
      </template>
    </el-page-header>

    <el-card v-if="hazard" shadow="never" class="block">
      <template #header>
        <span>{{ hazard.hazard_no }}</span>
        <el-tag :type="STATUS_TAG[hazard.status]" class="tag-gap">{{ hazard.status }}</el-tag>
        <el-tag :type="LEVEL_TAG[hazard.hazard_level]" class="tag-gap">{{ hazard.hazard_level }}</el-tag>
        <el-tag v-if="hazard.overdue" type="danger" effect="dark" class="tag-gap">超期</el-tag>
      </template>
      <el-descriptions :column="2" border>
        <el-descriptions-item label="隐患类型">{{ hazard.hazard_type }}</el-descriptions-item>
        <el-descriptions-item label="隐患位置">{{ hazard.location }}</el-descriptions-item>
        <el-descriptions-item label="上报人">{{ hazard.reporter }}</el-descriptions-item>
        <el-descriptions-item label="上报时间">{{ hazard.created_at }}</el-descriptions-item>
        <el-descriptions-item label="责任人">{{ hazard.owner || '待分派' }}</el-descriptions-item>
        <el-descriptions-item label="整改期限">
          <span :class="{ overdue: hazard.overdue }">{{ hazard.due_date }}</span>
        </el-descriptions-item>
        <el-descriptions-item label="图片">
          <a v-if="hazard.image_url" :href="hazard.image_url" target="_blank" rel="noopener">查看图片</a>
          <span v-else>无</span>
        </el-descriptions-item>
        <el-descriptions-item label="问题描述" :span="2">
          <div class="description">{{ hazard.description }}</div>
        </el-descriptions-item>
      </el-descriptions>
    </el-card>

    <el-card v-if="hazard" shadow="never" class="block">
      <template #header>整改信息</template>
      <el-descriptions :column="2" border>
        <el-descriptions-item label="整改要求">
          限期 {{ hazard.due_date }} 前完成整改（{{ hazard.hazard_level }}隐患）
        </el-descriptions-item>
        <el-descriptions-item label="整改措施">
          {{ hazard.rectification_measure || '待责任人提交' }}
        </el-descriptions-item>
        <el-descriptions-item label="整改结果">
          {{ hazard.rectification_result || '待责任人提交' }}
        </el-descriptions-item>
        <el-descriptions-item label="验收意见">
          {{ hazard.acceptance_comment || '待验收后填写' }}
        </el-descriptions-item>
      </el-descriptions>
    </el-card>

    <el-card v-if="hazard" shadow="never" class="block">
      <template #header>状态流转记录</template>
      <el-timeline v-if="flowRecords.length">
        <el-timeline-item
          v-for="record in flowRecords"
          :key="record.id"
          :timestamp="record.created_at"
          :color="ACTION_COLOR[record.action] || '#909399'"
        >
          <div class="flow-action">{{ record.action }}</div>
          <div class="flow-meta">
            {{ record.operator }}
            <template v-if="record.from_status">（{{ record.from_status }} → {{ record.to_status }}）</template>
          </div>
          <div v-if="record.comment" class="flow-comment">意见：{{ record.comment }}</div>
        </el-timeline-item>
      </el-timeline>
      <el-empty v-else description="暂无流转记录" :image-size="60" />
    </el-card>

    <el-card v-if="hazard" shadow="never" class="block">
      <template #header>操作区（当前角色：{{ currentRole }}）</template>

      <el-alert
        v-if="stateConflict"
        type="warning"
        :closable="false"
        class="conflict-alert"
        title="当前状态已变化，请刷新后重试"
      >
        <el-button size="small" type="primary" @click="fetchDetail">刷新</el-button>
      </el-alert>

      <el-form
        v-if="showAssign"
        ref="assignRef"
        :model="assignForm"
        :rules="assignRules"
        label-width="92px"
        class="action-form"
      >
        <el-form-item label="责任人" prop="owner">
          <el-select v-model="assignForm.owner" placeholder="请选择责任人" style="width: 220px">
            <el-option v-for="person in DEMO_PERSONS" :key="person" :label="person" :value="person" />
          </el-select>
        </el-form-item>
        <el-form-item label="整改期限" prop="due_date">
          <el-date-picker
            v-model="assignForm.due_date"
            type="date"
            value-format="YYYY-MM-DD"
            :disabled-date="disabledDate"
            placeholder="缺省沿用上报期限"
          />
        </el-form-item>
        <el-form-item label="审核意见">
          <el-input v-model="assignForm.comment" type="textarea" :rows="2" maxlength="200" show-word-limit placeholder="选填" />
        </el-form-item>
        <el-button type="primary" :loading="submitting" @click="onAssign">提交分派</el-button>
      </el-form>

      <el-form
        v-else-if="showRectify"
        ref="rectifyRef"
        :model="rectifyForm"
        :rules="rectifyRules"
        label-width="92px"
        class="action-form"
      >
        <el-form-item label="整改措施" prop="measure">
          <el-input v-model="rectifyForm.measure" type="textarea" :rows="2" maxlength="500" show-word-limit placeholder="如：清理通道并复位消防设施" />
        </el-form-item>
        <el-form-item label="整改结果" prop="result">
          <el-input v-model="rectifyForm.result" type="textarea" :rows="2" maxlength="500" show-word-limit placeholder="如：已清理并设置禁放标识" />
        </el-form-item>
        <el-button type="primary" :loading="submitting" @click="onRectify">提交整改</el-button>
      </el-form>

      <el-form
        v-else-if="showAcceptance"
        ref="acceptRef"
        :model="acceptForm"
        :rules="acceptRules"
        label-width="92px"
        class="action-form"
      >
        <el-form-item label="验收结论" prop="accepted">
          <el-radio-group v-model="acceptForm.accepted">
            <el-radio :value="true">验收通过（关闭隐患）</el-radio>
            <el-radio :value="false">验收退回（回到整改中）</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="验收意见">
          <el-input v-model="acceptForm.comment" type="textarea" :rows="2" maxlength="200" show-word-limit placeholder="选填；退回时建议填写退回原因" />
        </el-form-item>
        <el-button type="primary" :loading="submitting" @click="onAccept">提交验收</el-button>
      </el-form>

      <div v-else class="action-hint">{{ actionHint }}</div>
    </el-card>
  </div>
</template>

<style scoped>
.page-header {
  margin-bottom: 14px;
}

.header-title {
  font-size: 16px;
  font-weight: 600;
}

.block {
  margin-bottom: 14px;
}

.tag-gap {
  margin-left: 10px;
}

.description {
  white-space: pre-wrap;
}

.overdue {
  color: #f56c6c;
  font-weight: 600;
}

.flow-action {
  font-weight: 600;
}

.flow-meta {
  color: #909399;
  font-size: 13px;
}

.flow-comment {
  color: #606266;
  font-size: 13px;
}

.action-form {
  max-width: 560px;
}

.action-hint {
  color: #909399;
  background: #f4f4f5;
  border-radius: 4px;
  padding: 12px 16px;
}

.conflict-alert {
  margin-bottom: 12px;
}
</style>

