#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import csv
from pathlib import Path

try:
    from openpyxl import Workbook
    from openpyxl.utils import get_column_letter
    from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
    from openpyxl.worksheet.page import PageMargins
    from openpyxl.worksheet.pagebreak import Break
except ImportError as e:
    raise SystemExit("Missing dependency: openpyxl. Install with: pip install openpyxl")

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "training" / "handouts"
CSV_DIR = OUT_DIR / "csv"
XLSX_PATH = OUT_DIR / "cookware_knowledge_summary_zh.xlsx"


def display_len(s: str) -> int:
    total = 0
    for ch in str(s):
        o = ord(ch)
        if o >= 0x4E00:  # CJK Unified Ideographs and above (roughly)
            total += 2
        else:
            total += 1
    return total


def set_common_sheet_features(ws):
    ws.freeze_panes = "A2"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.page_margins = PageMargins(left=0.5, right=0.5, top=0.6, bottom=0.6, header=0.3, footer=0.3)
    ws.print_title_rows = "1:1"
    ws.print_options.gridLines = True


def style_header(ws, last_col_idx: int):
    header_font = Font(bold=True)
    header_fill = PatternFill("solid", fgColor="DDDDDD")
    center = Alignment(horizontal="center", vertical="center", wrap_text=True)
    thin = Side(style="thin", color="CCCCCC")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for col in range(1, last_col_idx + 1):
        cell = ws.cell(row=1, column=col)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = center
        cell.border = border
    ws.row_dimensions[1].height = 24


def autofit_columns(ws, max_width: int = 48):
    for col in range(1, ws.max_column + 1):
        letter = get_column_letter(col)
        max_len = 0
        for row in range(1, ws.max_row + 1):
            val = ws.cell(row=row, column=col).value
            if val is None:
                continue
            max_len = max(max_len, display_len(val))
        width = min(max_len * 1.2 + 2, max_width)
        ws.column_dimensions[letter].width = width


def write_sheet(ws, headers, rows):
    ws.append(headers)
    for r in rows:
        ws.append(r)
    set_common_sheet_features(ws)
    style_header(ws, len(headers))
    # Auto filter across the full used range
    ws.auto_filter.ref = f"A1:{get_column_letter(ws.max_column)}{ws.max_row}"
    autofit_columns(ws)
    # Add a manual page break if long
    if ws.max_row > 35:
        ws.row_breaks.append(Break(id=36))


def build_workbook():
    wb = Workbook()
    # Remove default sheet
    wb.remove(wb.active)

    # 1) 材料速查
    ws1 = wb.create_sheet("材料速查")
    headers1 = [
        "材料",
        "导热/均匀性",
        "重量",
        "耐用/维护",
        "电磁炉适配",
        "典型场景",
        "要点",
    ]
    rows1 = [
        [
            "不锈钢(304/316)",
            "导热一般，复合底/复合层可改善均匀性",
            "中等",
            "耐腐蚀、维护简单；易留水渍可用柠檬酸/白醋清洁",
            "单层通常不适配；带磁底/复合底可适配",
            "煮面/煲汤/焖煮/日常多用途",
            "选用食品接触级材质；推荐复合底避免糊底",
        ],
        [
            "铝(纯铝/合金)",
            "导热快、均匀性好",
            "轻",
            "裸铝易变色与反应，需阳极或涂层保护",
            "铝本体不感应；需加磁钢底/复合结构",
            "煎蛋/快炒(配不粘涂层)/奶锅/平底锅",
            "注意酸碱菜品；阳极硬化更耐磨",
        ],
        [
            "铸铁",
            "导热慢但蓄热强，均匀性中上",
            "重",
            "极耐用；需养锅防锈，避免长时间浸泡",
            "是(铁磁性强，适配性好)",
            "煎牛排/铁板/炖煮/烤箱",
            "预热充分、保温稳；珐琅层可免养锅",
        ],
        [
            "碳钢",
            "导热快，均匀性中等",
            "中等",
            "需开锅与定期维护防锈",
            "是(多数可用)",
            "中式炒锅/铁锅快炒",
            "薄锅壁响应快；表面会形成油膜不粘层",
        ],
        [
            "铜",
            "导热极佳、响应迅速",
            "中等",
            "需保养抛光；内衬(不锈钢/锡)更安全",
            "否(需复合结构才可)",
            "糖温控制/酱汁/精细烹调",
            "成本高；注意与食材反应，需内衬",
        ],
        [
            "多层复合(3/5/7层)",
            "均匀性好、热响应平衡",
            "中等",
            "耐用、变形抗性好",
            "可(外层磁性不锈钢)",
            "全能型锅具；煎炒炖多场景",
            "层数并非越多越好，取决于芯材与厚度",
        ],
        [
            "珐琅铸铁",
            "与铸铁类似，均匀蓄热强",
            "重",
            "耐腐蚀，免开锅；避免重摔与干烧",
            "是",
            "炖锅/焖锅/烤箱",
            "彩色珐琅美观；内珐琅更耐酸",
        ],
        [
            "硬质阳极氧化铝",
            "导热好，表面更耐磨",
            "轻",
            "表面硬度高、耐腐蚀；可不粘或裸用",
            "需磁底方可用电磁炉",
            "轻量化日常锅具",
            "避免强碱洗涤；深色更耐指纹",
        ],
    ]
    write_sheet(ws1, headers1, rows1)

    # 2) 涂层体系
    ws2 = wb.create_sheet("涂层体系")
    headers2 = [
        "体系",
        "不粘表现",
        "耐温参考",
        "耐磨/刮",
        "洗碗机",
        "适用材质",
        "注意",
    ]
    rows2 = [
        [
            "PTFE(特氟龙)",
            "优异不粘，油量需求低",
            "≤260°C(短时)，避免空烧",
            "一般-良好(与层数/硬度相关)",
            "多数可，但建议手洗延寿",
            "铝基/不锈钢基(需底涂)",
            "避免金属铲；PFOA已禁用需声明",
        ],
        [
            "陶瓷涂层",
            "初期不粘良好，随使用衰减",
            "≤300°C(短时)",
            "耐刮性较好，但抗油污劣化较快",
            "可洗碗机，但建议手洗",
            "铝基/不锈钢基",
            "避免高糖高脂长时干煎；清洁及时",
        ],
        [
            "搪瓷/珐琅",
            "不属不粘，表面致密易清洁",
            "≥300°C",
            "硬度高，抗刮优",
            "可",
            "铸铁/钢基",
            "避免重摔；点状气孔非功能缺陷",
        ],
        [
            "硬质阳极氧化",
            "不属化学不粘；表面硬耐磨",
            "≥300°C",
            "优",
            "可",
            "铝基",
            "可加物理不粘；避免强碱浸泡",
        ],
        [
            "调味油膜(物理不粘)",
            "使用后逐步形成弱不粘",
            "高温可用",
            "与保养相关",
            "不可洗碗机",
            "碳钢/铸铁",
            "需定期补油保养；遇酸会削弱",
        ],
    ]
    write_sheet(ws2, headers2, rows2)

    # 3) 结构与工艺
    ws3 = wb.create_sheet("结构与工艺")
    headers3 = [
        "结构/工艺",
        "受热均匀",
        "变形抗性",
        "重量",
        "成本",
        "适用",
    ]
    rows3 = [
        [
            "单层不锈钢(拉伸)",
            "低-中",
            "中",
            "中",
            "低",
            "入门锅具、汤锅",
        ],
        [
            "铝芯复合底(贴底)",
            "中-高",
            "中-高",
            "中",
            "中",
            "不锈钢锅常用，改善糊底",
        ],
        [
            "三层复合全身(不锈钢-铝-不锈钢)",
            "高",
            "高",
            "中",
            "中-高",
            "煎炒通用、均匀控温",
        ],
        [
            "五层/七层多层复合",
            "高(响应更稳)",
            "高",
            "中-偏重",
            "高",
            "专业/高端定位",
        ],
        [
            "压铸铝锅体",
            "中-高",
            "中-高(厚壁)",
            "轻-中",
            "中",
            "不粘锅/造型自由",
        ],
        [
            "旋压/拉伸成型",
            "取决于厚度",
            "中",
            "轻-中",
            "低-中",
            "平底锅/奶锅",
        ],
        [
            "锻造/锤纹(局部增厚)",
            "中-高",
            "高",
            "中",
            "中-高",
            "中高端铝锅/不粘锅",
        ],
        [
            "厚底薄壁设计",
            "底部均匀更好",
            "中",
            "轻-中",
            "中",
            "兼顾响应与均匀",
        ],
    ]
    write_sheet(ws3, headers3, rows3)

    # 4) 合规与文件
    ws4 = wb.create_sheet("合规与文件")
    headers4 = [
        "市场/标准",
        "适用",
        "文件/测试",
        "备注",
    ]
    rows4 = [
        [
            "中国 GB 4806/GB 31604 系列",
            "食品接触材料通用与迁移",
            "第三方检测报告、材质证明",
            "区分不锈钢/铝/涂层；按接触介质测试",
        ],
        [
            "欧盟 1935/2004 & 2023/2006(GMP)",
            "通用框架与良好生产规范",
            "DoC 合格声明、迁移测试",
            "配合特定材料标准使用",
        ],
        [
            "德国 LFGB",
            "德系市场普遍要求",
            "LFGB 检测报告",
            "强调感官与特定迁移",
        ],
        [
            "美国 FDA 21 CFR(相关条款)",
            "材料接触合规",
            "供应商声明/测试",
            "并无统一 DoC 模板",
        ],
        [
            "REACH/ROHS/POP(含PFOA/PFAS)",
            "有害物质限制",
            "SVHC/总氟/有机氟评估",
            "关注地区法规更新",
        ],
        [
            "标签与说明书",
            "安全使用与维护",
            "材质/容量/适配图标",
            "电磁炉、烤箱、安全温度等",
        ],
    ]
    write_sheet(ws4, headers4, rows4)

    # 5) 质检与验收
    ws5 = wb.create_sheet("质检与验收")
    headers5 = [
        "项目",
        "方法/指标示例",
        "判定/关注",
    ]
    rows5 = [
        [
            "外观",
            "AQL抽检；划痕/凹坑/涂层流挂",
            "功能面无明显缺陷；装配稳固",
        ],
        [
            "尺寸/重量",
            "卡尺/秤；与图纸/公差比对",
            "尺寸在允差内；重量一致性",
        ],
        [
            "平整度/底凹凸",
            "平板+塞尺；热态翘曲",
            "≤0.3-0.5mm(视规格)；不明显翘曲",
        ],
        [
            "涂层附着力",
            "百格ISO 2409，3M胶带撕拉",
            "≤1级；无大面积脱落",
        ],
        [
            "硬度/耐磨",
            "铅笔硬度/磨耗轮循环",
            "达到宣称等级；无穿底",
        ],
        [
            "耐腐蚀",
            "盐雾/酸碱浸泡/洗碗机循环",
            "无锈蚀/起泡/严重失光",
        ],
        [
            "耐温突变",
            "热冲击(冷水泼洒/冷热交替)",
            "无开裂/显著变形",
        ],
        [
            "不粘性能",
            "煎蛋/煎饼脱离测试(低油)",
            "基本不粘；易清洁",
        ],
        [
            "电磁炉适配",
            "多机型功率/加热效率测试",
            "加热均匀；无报警断续",
        ],
        [
            "密封/漏水",
            "加水静置/倾倒；盖珠/边圈",
            "不渗漏；配件吻合",
        ],
    ]
    write_sheet(ws5, headers5, rows5)

    # 6) 场景与选型
    ws6 = wb.create_sheet("场景与选型")
    headers6 = [
        "需求/场景",
        "优先方案",
        "备选",
        "说明",
    ]
    rows6 = [
        [
            "快速炒菜",
            "碳钢炒锅/薄壁不锈钢复合锅",
            "铸铁(需臂力)",
            "火力响应快，翻炒轻便",
        ],
        [
            "低脂不粘",
            "PTFE不粘平底锅",
            "陶瓷涂层/硬阳加物理不粘",
            "避免金属铲；中小火使用",
        ],
        [
            "煎牛排",
            "铸铁/厚底多层复合",
            "铜芯复合",
            "高温锁汁，蓄热足",
        ],
        [
            "慢炖焖煮",
            "珐琅铸铁/厚底汤锅",
            "不锈钢复合汤锅",
            "小火稳定、保温好",
        ],
        [
            "煮汤/面",
            "不锈钢汤锅(复合底)",
            "铝合金奶锅",
            "容量刻度便于掌控",
        ],
        [
            "烤箱使用",
            "无塑件金属锅/珐琅铸铁",
            "多层复合(看手柄)",
            "确认手柄/盖子耐温",
        ],
        [
            "户外露营",
            "硬质阳极氧化铝轻量套锅",
            "碳钢薄锅",
            "轻便耐用，易清洁",
        ],
        [
            "入门预算",
            "铝合金不粘锅(合规涂层)",
            "单层不锈钢配复合底",
            "性价比优先，注意保养",
        ],
        [
            "专业厨师",
            "全身多层复合/铜芯复合",
            "铸铁/碳钢",
            "控温精准、耐久稳定",
        ],
    ]
    write_sheet(ws6, headers6, rows6)

    return wb


def save_wb_and_csv(wb: Workbook):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    CSV_DIR.mkdir(parents=True, exist_ok=True)
    wb.save(XLSX_PATH)
    # Export each sheet to CSV with UTF-8 BOM for Excel compatibility
    for ws in wb.worksheets:
        csv_path = CSV_DIR / f"{ws.title}.csv"
        with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            for row in ws.iter_rows(values_only=True):
                writer.writerow(["" if v is None else v for v in row])


if __name__ == "__main__":
    wb = build_workbook()
    save_wb_and_csv(wb)
