"""全局枚举与演示常量（系分 4.4.1.3 / 4.3.2 / PRD R1、R4、R8）。"""

from enum import Enum


class StrEnum(Enum):
    """以中文枚举值为准的字符串枚举（SQLite TEXT + 应用层枚举，系分 3.3.4）。"""

    def __str__(self) -> str:
        return str(self.value)


class HazardStatus(StrEnum):
    """隐患状态机（需求 6.6 / 系分 4.4.4，唯一合法迁移）。"""

    PENDING = "待审核"
    RECTIFYING = "整改中"
    WAIT_ACCEPT = "待验收"
    CLOSED = "已关闭"


class HazardLevel(StrEnum):
    """隐患等级（A01 默认口径）。"""

    GENERAL = "一般"
    MAJOR = "较大"
    CRITICAL = "重大"


class HazardType(StrEnum):
    """隐患专业分类（A02 默认口径）。"""

    FIRE = "消防安全"
    ELECTRIC = "用电安全"
    FACILITY = "设备设施"
    ENVIRONMENT = "环境保护"
    OCCUPATION = "职业健康"
    OTHER = "其他"


class FlowAction(StrEnum):
    """流转记录动作（系分 4.4.1.3）。"""

    SUBMIT = "上报提交"
    ASSIGN = "审核分派"
    RECTIFY = "提交整改"
    ACCEPT = "验收通过"
    REJECT = "验收退回"


# 枚举全量取值（普通类属性；类体内定义会被 Enum 误建为成员，导致迭代失败）
HazardStatus.ALL = [HazardStatus.PENDING, HazardStatus.RECTIFYING, HazardStatus.WAIT_ACCEPT, HazardStatus.CLOSED]
HazardLevel.ALL = [HazardLevel.GENERAL, HazardLevel.MAJOR, HazardLevel.CRITICAL]
HazardType.ALL = [
    HazardType.FIRE,
    HazardType.ELECTRIC,
    HazardType.FACILITY,
    HazardType.ENVIRONMENT,
    HazardType.OCCUPATION,
    HazardType.OTHER,
]
FlowAction.ALL = [FlowAction.SUBMIT, FlowAction.ASSIGN, FlowAction.RECTIFY, FlowAction.ACCEPT, FlowAction.REJECT]


class DemoPerson:
    """演示人员库（PRD R8：虚拟姓名，不落库）。"""

    ZHANG_WEI = "张伟"
    CHEN_JING = "陈静"
    WANG_FANG = "王芳"
    LI_QIANG = "李强"
    LIU_YANG = "刘洋"
    ZHAO_MIN = "赵敏"

    ALL = [ZHANG_WEI, CHEN_JING, WANG_FANG, LI_QIANG, LIU_YANG, ZHAO_MIN]


# 安全管理人员演示人（顶栏角色=安全管理人员时的默认 operator，PRD 示例口径）
DEMO_MANAGER = DemoPerson.CHEN_JING

