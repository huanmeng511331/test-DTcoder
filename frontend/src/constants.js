// 与后端枚举一致的展示常量（系分 4.4.1.3）
export const STATUS_OPTIONS = ['待审核', '整改中', '待验收', '已关闭']
export const LEVEL_OPTIONS = ['一般', '较大', '重大']
export const TYPE_OPTIONS = ['消防安全', '用电安全', '设备设施', '环境保护', '职业健康', '其他']
export const DEMO_PERSONS = ['张伟', '陈静', '王芳', '李强', '刘洋', '赵敏']

export const STATUS_TAG = {
  待审核: 'warning',
  整改中: 'primary',
  待验收: 'info',
  已关闭: 'success',
}

export const LEVEL_TAG = {
  一般: 'info',
  较大: 'warning',
  重大: 'danger',
}

// 流转时间轴节点配色
export const ACTION_COLOR = {
  上报提交: '#909399',
  审核分派: '#e6a23c',
  提交整改: '#409eff',
  验收通过: '#67c23a',
  验收退回: '#f56c6c',
}

export function todayStr() {
  const now = new Date()
  const month = String(now.getMonth() + 1).padStart(2, '0')
  const day = String(now.getDate()).padStart(2, '0')
  return `${now.getFullYear()}-${month}-${day}`
}

