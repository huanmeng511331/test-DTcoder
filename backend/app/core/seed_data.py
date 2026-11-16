"""演示种子数据（PRD 4.2 契约，系分 4.3.5）。全部为模拟数据，无真实敏感信息（R8）。

统计契约基准（演示日 2026-11-13）：
- 状态：待审核 1 / 整改中 4 / 待验收 3 / 已关闭 7
- 等级：一般 8 / 较大 5 / 重大 2
- 类型：消防安全 4 / 用电安全 3 / 设备设施 3 / 环境保护 2 / 职业健康 2 / 其他 1
- 超期未整改：2（#6、#7）
- 近 7 日趋势：new=1/1/2/0/2/2/1，closed=0/0/0/2/2/3/0（11-07..11-13）
"""

from app.core.constants import DEMO_MANAGER, FlowAction, HazardStatus
from app.models.hazard import Hazard
from app.models.hazard_flow_record import HazardFlowRecord


def _flows(hazard_id: int, actions: list[dict]) -> list[HazardFlowRecord]:
    return [HazardFlowRecord(hazard_id=hazard_id, **action) for action in actions]


def _submit(operator: str, at: str) -> dict:
    """上报提交（from_status 为 NULL，系分 4.4.1.2）。"""

    return {
        "action": str(FlowAction.SUBMIT),
        "from_status": None,
        "to_status": str(HazardStatus.PENDING),
        "operator": operator,
        "comment": None,
        "created_at": at,
    }


def _assign(at: str, comment: str | None) -> dict:
    return {
        "action": str(FlowAction.ASSIGN),
        "from_status": str(HazardStatus.PENDING),
        "to_status": str(HazardStatus.RECTIFYING),
        "operator": DEMO_MANAGER,
        "comment": comment,
        "created_at": at,
    }


def _rectify(operator: str, at: str) -> dict:
    return {
        "action": str(FlowAction.RECTIFY),
        "from_status": str(HazardStatus.RECTIFYING),
        "to_status": str(HazardStatus.WAIT_ACCEPT),
        "operator": operator,
        "comment": None,
        "created_at": at,
    }


def _accept(at: str, comment: str) -> dict:
    return {
        "action": str(FlowAction.ACCEPT),
        "from_status": str(HazardStatus.WAIT_ACCEPT),
        "to_status": str(HazardStatus.CLOSED),
        "operator": DEMO_MANAGER,
        "comment": comment,
        "created_at": at,
    }


def build_seed_rows() -> tuple[list[Hazard], list[HazardFlowRecord]]:
    """按 PRD 4.2 种子表构造 15 条隐患与按状态推导的流转记录（幂等写入由 T01 控制）。"""

    # 字段顺序：id, hazard_no, type, level, location, description, reporter, owner,
    #           due_date, status, measure, result, accept_comment, created_at, updated_at
    rows = [
        (1, "YH-20261113-001", "消防安全", "一般", "3号厂房东侧消防通道",
         "消防通道堆放杂物，影响应急疏散", "张伟", None, "2026-11-18", HazardStatus.PENDING,
         None, None, None, "2026-11-13 09:12:35", "2026-11-13 09:12:35"),
        (2, "YH-20261112-002", "用电安全", "重大", "配电室B柜旁杂物堆放",
         "配电室B柜旁堆放纸箱杂物，存在短路起火风险", "张伟", "李强", "2026-11-14", HazardStatus.RECTIFYING,
         None, None, None, "2026-11-12 10:05:00", "2026-11-12 11:05:00"),
        (3, "YH-20261112-003", "消防安全", "一般", "2号仓库灭火器过期",
         "2号仓库消防干粉灭火器两具压力表指针在红区，超期未更换", "陈静", "李强", "2026-11-18", HazardStatus.RECTIFYING,
         None, None, None, "2026-11-12 09:30:00", "2026-11-12 10:30:00"),
        (4, "YH-20261111-004", "设备设施", "较大", "2号车间行车限位失效",
         "2号车间行车上升限位开关失效，存在冲顶风险", "王芳", "刘洋", "2026-11-16", HazardStatus.WAIT_ACCEPT,
         "更换行车上升限位开关并做联动测试", "已更换限位开关，试吊运行正常", None,
         "2026-11-11 14:20:00", "2026-11-11 16:20:00"),
        (5, "YH-20261111-005", "环境保护", "一般", "危废暂存间标识缺失",
         "危废暂存间未张贴危险废物标识与分类标签", "陈静", "赵敏", "2026-11-15", HazardStatus.WAIT_ACCEPT,
         "补充张贴危废标识并建立管理台账", "标识已张贴，台账已建立", None,
         "2026-11-11 10:40:00", "2026-11-11 12:40:00"),
        (6, "YH-20261106-006", "职业健康", "一般", "喷涂工位防尘面具破损",
         "喷涂工位作业人员防尘面具滤棉破损，未及时更换", "王芳", "张伟", "2026-11-08", HazardStatus.RECTIFYING,
         None, None, None, "2026-11-06 11:00:00", "2026-11-06 12:00:00"),
        (7, "YH-20261109-007", "用电安全", "一般", "1号厂房插座松动",
         "1号厂房东侧插座外壳破裂、接线松动，有漏电风险", "王芳", "刘洋", "2026-11-12", HazardStatus.RECTIFYING,
         None, None, None, "2026-11-09 15:30:00", "2026-11-09 16:30:00"),
        (8, "YH-20261109-008", "消防安全", "较大", "3号厂房疏散指示损坏",
         "3号厂房二楼消防疏散指示灯损坏，紧急情况下无法引导疏散", "张伟", "李强", "2026-11-13", HazardStatus.WAIT_ACCEPT,
         "更换二楼损坏疏散指示灯", "已更换并逐层测试正常", None,
         "2026-11-09 09:50:00", "2026-11-09 11:50:00"),
        (9, "YH-20261108-009", "设备设施", "一般", "空压机防护罩缺失",
         "空压机皮带轮防护罩缺失，存在机械伤害风险", "陈静", "赵敏", "2026-11-12", HazardStatus.CLOSED,
         "加装空压机皮带轮防护罩", "防护罩已安装到位并固定", "现场核验合格，同意关闭",
         "2026-11-08 10:15:00", "2026-11-10 10:30:00"),
        (10, "YH-20261107-010", "环境保护", "较大", "雨水排口油污",
         "雨水排口周边发现油污痕迹，疑似设备漏油", "张伟", "赵敏", "2026-11-11", HazardStatus.CLOSED,
         "检修漏油设备并清理排口油污", "漏油点已修复，排口及周边清理完毕", "复查无油污，验收通过",
         "2026-11-07 09:40:00", "2026-11-10 14:00:00"),
        (11, "YH-20261106-011", "职业健康", "较大", "打磨工位噪声超标",
         "打磨工位噪声检测超标，岗位未配备听力防护装备", "王芳", "刘洋", "2026-11-10", HazardStatus.CLOSED,
         "更换低噪声设备并为岗位配备降噪耳塞", "降噪措施完成，耳塞已发放并培训", "复测噪声达标，验收通过",
         "2026-11-06 13:20:00", "2026-11-11 10:00:00"),
        (12, "YH-20261105-012", "消防安全", "一般", "宿舍楼道堆放纸箱",
         "宿舍楼道堆放纸箱杂物，堵塞消防疏散通道", "陈静", "张伟", "2026-11-08", HazardStatus.CLOSED,
         "清理楼道杂物并设置禁放标识", "已清理并设置禁放标识", "现场确认通道畅通，验收通过",
         "2026-11-05 16:10:00", "2026-11-11 15:30:00"),
        (13, "YH-20261105-013", "其他", "一般", "围墙西侧照明不足",
         "围墙西侧照明灯具损坏，夜间巡检视野不足", "王芳", "李强", "2026-11-09", HazardStatus.CLOSED,
         "更换损坏灯具并增设巡检照明点", "照明已恢复正常", "夜间巡检确认亮度足够，验收通过",
         "2026-11-05 09:25:00", "2026-11-12 09:40:00"),
        (14, "YH-20261104-014", "用电安全", "较大", "临时电缆拖地过道",
         "临时电缆拖地穿过人员过道，未做任何防护", "张伟", "刘洋", "2026-11-07", HazardStatus.CLOSED,
         "架设电缆桥架并设置过道防护盖板", "电缆已架空敷设，防护盖板到位", "验收合格，同意关闭",
         "2026-11-04 14:00:00", "2026-11-12 11:20:00"),
        (15, "YH-20261103-015", "设备设施", "重大", "起重机钢丝绳断丝",
         "起重机钢丝绳出现多处断丝，超过报废标准", "王芳", "赵敏", "2026-11-06", HazardStatus.CLOSED,
         "立即停用并更换钢丝绳，做载荷试验", "钢丝绳已更换，载荷试验合格后恢复使用", "检验报告合格，同意关闭",
         "2026-11-03 10:10:00", "2026-11-12 16:00:00"),
    ]

    hazards = [
        Hazard(
            id=r[0], hazard_no=r[1], hazard_type=r[2], hazard_level=r[3],
            location=r[4], description=r[5], reporter=r[6], owner=r[7],
            due_date=r[8], status=str(r[9]),
            rectification_measure=r[10], rectification_result=r[11],
            acceptance_comment=r[12], image_url=None,
            created_at=r[13], updated_at=r[14],
        )
        for r in rows
    ]

    flows: list[HazardFlowRecord] = []
    flows += _flows(1, [_submit("张伟", "2026-11-13 09:12:35")])
    flows += _flows(2, [
        _submit("张伟", "2026-11-12 10:05:00"),
        _assign("2026-11-12 11:05:00", "重点部位，请两日内清理并核查配电柜"),
    ])
    flows += _flows(3, [
        _submit("陈静", "2026-11-12 09:30:00"),
        _assign("2026-11-12 10:30:00", "请更换过期灭火器并补充检查记录"),
    ])
    flows += _flows(4, [
        _submit("王芳", "2026-11-11 14:20:00"),
        _assign("2026-11-11 15:20:00", "请联系设备部尽快维修"),
        _rectify("刘洋", "2026-11-11 16:20:00"),
    ])
    flows += _flows(5, [
        _submit("陈静", "2026-11-11 10:40:00"),
        _assign("2026-11-11 11:40:00", "按危废管理要求补齐标识"),
        _rectify("赵敏", "2026-11-11 12:40:00"),
    ])
    flows += _flows(6, [
        _submit("王芳", "2026-11-06 11:00:00"),
        _assign("2026-11-06 12:00:00", "请立即更换滤棉并核查同岗位防护用品"),
    ])
    flows += _flows(7, [
        _submit("王芳", "2026-11-09 15:30:00"),
        _assign("2026-11-09 16:30:00", "请断电检修并更换插座面板"),
    ])
    flows += _flows(8, [
        _submit("张伟", "2026-11-09 09:50:00"),
        _assign("2026-11-09 10:50:00", "请尽快更换并全楼检查"),
        _rectify("李强", "2026-11-09 11:50:00"),
    ])
    flows += _flows(9, [
        _submit("陈静", "2026-11-08 10:15:00"),
        _assign("2026-11-08 11:15:00", "请按设备安全要求加装防护罩"),
        _rectify("赵敏", "2026-11-08 12:15:00"),
        _accept("2026-11-10 10:30:00", "现场核验合格，同意关闭"),
    ])
    flows += _flows(10, [
        _submit("张伟", "2026-11-07 09:40:00"),
        _assign("2026-11-07 10:40:00", "先控制油污扩散，再检修漏点"),
        _rectify("赵敏", "2026-11-07 11:40:00"),
        _accept("2026-11-10 14:00:00", "复查无油污，验收通过"),
    ])
    flows += _flows(11, [
        _submit("王芳", "2026-11-06 13:20:00"),
        _assign("2026-11-06 14:20:00", "请按职业健康要求限期治理"),
        _rectify("刘洋", "2026-11-06 15:20:00"),
        _accept("2026-11-11 10:00:00", "复测噪声达标，验收通过"),
    ])
    flows += _flows(12, [
        _submit("陈静", "2026-11-05 16:10:00"),
        _assign("2026-11-05 17:10:00", "请当日清理并宣传教育"),
        _rectify("张伟", "2026-11-05 18:10:00"),
        _accept("2026-11-11 15:30:00", "现场确认通道畅通，验收通过"),
    ])
    flows += _flows(13, [
        _submit("王芳", "2026-11-05 09:25:00"),
        _assign("2026-11-05 10:25:00", "请尽快恢复照明"),
        _rectify("李强", "2026-11-05 11:25:00"),
        _accept("2026-11-12 09:40:00", "夜间巡检确认亮度足够，验收通过"),
    ])
    flows += _flows(14, [
        _submit("张伟", "2026-11-04 14:00:00"),
        _assign("2026-11-04 15:00:00", "请及时规整电缆"),
        _rectify("刘洋", "2026-11-04 16:00:00"),
        _accept("2026-11-12 11:20:00", "验收合格，同意关闭"),
    ])
    flows += _flows(15, [
        _submit("王芳", "2026-11-03 10:10:00"),
        _assign("2026-11-03 11:10:00", "重大隐患，立即停用设备"),
        _rectify("赵敏", "2026-11-03 12:10:00"),
        _accept("2026-11-12 16:00:00", "检验报告合格，同意关闭"),
    ])

    return hazards, flows

