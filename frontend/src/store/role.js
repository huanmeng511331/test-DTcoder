import { ref } from 'vue'

// 演示角色机制（PRD R4/A07）：无登录，顶栏切换当前角色模拟操作资格
export const ROLES = ['上报人', '安全管理人员', '责任人']

// 各角色默认演示人（R8）；「责任人」取隐患 owner
const ROLE_OPERATOR = {
  上报人: '张伟',
  安全管理人员: '陈静',
}

export const currentRole = ref('安全管理人员')

export function operatorFor(hazard) {
  if (currentRole.value === '责任人') return hazard?.owner || ''
  return ROLE_OPERATOR[currentRole.value] || ''
}

