<script setup>
import { reactive, ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { createHazard, extractError } from '../api/hazard'
import { DEMO_PERSONS, LEVEL_OPTIONS, TYPE_OPTIONS, todayStr } from '../constants'

const props = defineProps({
  modelValue: { type: Boolean, default: false },
})
const emit = defineEmits(['update:modelValue', 'success'])

const formRef = ref()
const submitting = ref(false)

const form = reactive({
  reporter: '',
  location: '',
  hazard_type: '',
  hazard_level: '一般',
  description: '',
  due_date: todayStr(),
  image_url: '',
})

// 前端校验（F2-R1~R3：必填、长度、期限下限、URL 格式），后端兜底（W02）
const rules = {
  reporter: [{ required: true, message: '请选择上报人', trigger: 'change' }],
  location: [
    { required: true, message: '请输入隐患位置', trigger: 'blur' },
    { min: 1, max: 50, message: '位置长度 1-50 字符', trigger: 'blur' },
  ],
  hazard_type: [{ required: true, message: '请选择隐患类型', trigger: 'change' }],
  hazard_level: [{ required: true, message: '请选择隐患等级', trigger: 'change' }],
  description: [
    { required: true, message: '请输入问题描述', trigger: 'blur' },
    { min: 1, max: 200, message: '描述长度 1-200 字符', trigger: 'blur' },
  ],
  due_date: [{ required: true, message: '请选择整改期限', trigger: 'change' }],
  image_url: [
    { type: 'url', message: '图片地址须为合法 URL（http/https）', trigger: 'blur' },
    { max: 500, message: 'URL 长度不超过 500 字符', trigger: 'blur' },
  ],
}

// 期限不允许早于当日
function disabledDate(date) {
  const today = new Date(todayStr())
  return date.getTime() < today.getTime()
}

watch(
  () => props.modelValue,
  (visible) => {
    if (visible) {
      form.reporter = ''
      form.location = ''
      form.hazard_type = ''
      form.hazard_level = '一般'
      form.description = ''
      form.due_date = todayStr()
      form.image_url = ''
      formRef.value?.clearValidate()
    }
  },
)

async function onSubmit() {
  try {
    await formRef.value.validate()
  } catch {
    return
  }
  submitting.value = true
  try {
    await createHazard({ ...form, image_url: form.image_url || null })
    ElMessage.success('上报成功')
    emit('update:modelValue', false)
    emit('success')
  } catch (err) {
    // 失败保留表单内容（F2-R5）
    ElMessage.error(`上报失败：${extractError(err)}`)
  } finally {
    submitting.value = false
  }
}

function onCancel() {
  emit('update:modelValue', false)
}
</script>

<template>
  <el-dialog
    :model-value="modelValue"
    title="隐患上报"
    width="640px"
    :close-on-click-modal="false"
    @update:model-value="(value) => emit('update:modelValue', value)"
  >
    <el-form ref="formRef" :model="form" :rules="rules" label-width="92px">
      <el-form-item label="上报人" prop="reporter">
        <el-select v-model="form.reporter" placeholder="请选择上报人" style="width: 100%">
          <el-option v-for="person in DEMO_PERSONS" :key="person" :label="person" :value="person" />
        </el-select>
      </el-form-item>
      <el-form-item label="隐患位置" prop="location">
        <el-input v-model="form.location" maxlength="50" show-word-limit placeholder="如：3号厂房东侧消防通道" />
      </el-form-item>
      <el-form-item label="隐患类型" prop="hazard_type">
        <el-select v-model="form.hazard_type" placeholder="请选择隐患类型" style="width: 100%">
          <el-option v-for="item in TYPE_OPTIONS" :key="item" :label="item" :value="item" />
        </el-select>
      </el-form-item>
      <el-form-item label="隐患等级" prop="hazard_level">
        <el-radio-group v-model="form.hazard_level">
          <el-radio v-for="item in LEVEL_OPTIONS" :key="item" :value="item">{{ item }}</el-radio>
        </el-radio-group>
      </el-form-item>
      <el-form-item label="问题描述" prop="description">
        <el-input
          v-model="form.description"
          type="textarea"
          :rows="3"
          maxlength="200"
          show-word-limit
          placeholder="描述隐患情况（1-200 字符）"
        />
      </el-form-item>
      <el-form-item label="整改期限" prop="due_date">
        <el-date-picker
          v-model="form.due_date"
          type="date"
          value-format="YYYY-MM-DD"
          :disabled-date="disabledDate"
          placeholder="选择整改期限"
          style="width: 100%"
        />
      </el-form-item>
      <el-form-item label="图片 URL" prop="image_url">
        <el-input v-model="form.image_url" placeholder="选填，http(s):// 开头" />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="onCancel">取消</el-button>
      <el-button type="primary" :loading="submitting" @click="onSubmit">提交</el-button>
    </template>
  </el-dialog>
</template>

