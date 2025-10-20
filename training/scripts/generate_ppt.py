#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
使用 python-pptx 生成《锅具知识培训》中文PPT，并生成简洁版PDF（基于内容渲染，便于打印）。

依赖：
  pip install python-pptx reportlab

运行：
  python training/scripts/generate_ppt.py
输出：
  training/ppt/cookware_training_zh.pptx
  training/ppt/cookware_training_zh.pdf
"""
from pathlib import Path
from typing import List, Dict

# PPT
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN

# PDF（简化渲染）
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / 'training' / 'ppt'
ASSETS_DIR = ROOT / 'training' / 'assets'

# 中文字体注册（尽量使用常见字体名；若缺失则回退到内置字体）
CN_FONTS = [
    ("SourceHanSansCN", "SourceHanSansCN-Regular.ttf"),
    ("NotoSansCJKsc", "NotoSansCJKsc-Regular.otf"),
    ("SimHei", "simhei.ttf"),
]

def register_cn_fonts():
    for fam, fname in CN_FONTS:
        for probe in [ASSETS_DIR / fname, Path('/usr/share/fonts') / fname, Path('.') / fname]:
            if probe.exists():
                try:
                    pdfmetrics.registerFont(TTFont(fam, str(probe)))
                    return fam
                except Exception:
                    continue
    return None


def build_slides_data() -> List[Dict]:
    slides = []

    def add(title: str, bullets: List[str], notes: str):
        slides.append({
            'title': title,
            'bullets': bullets,
            'notes': notes.strip()
        })

    # 1 封面
    add(
        '锅具知识培训',
        [
            '适用：外贸/采购/QC/销售/客服',
            '目标：快速理解材料、涂层、工艺、合规与质检',
            '版本：v1.0（示例模板，可按需扩展）',
        ],
        '本课面向非技术与技术岗位的共同语言建设，覆盖材料、涂层、制造结构、合规法规与质检要点。用于入职培训、买家沟通与页面内容编写的基础参考，便于统一话术与知识框架。'
    )

    # 2 课程目标与大纲
    add(
        '课程目标与大纲',
        [
            '理解主要材质：不锈钢、铝、铸铁/碳钢、铜等',
            '掌握涂层体系：PTFE、陶瓷、硬质阳极与保养',
            '制造结构：复底/全复合、把手连接、平整度',
            '合规法规：LFGB、(EU)10/2011、FDA、Prop 65、REACH、DoC示例',
            '质检验收：AQL、关键测试与常见缺陷',
            'FAQ与卖点话术、应用场景与选型、页面与素材要点',
            '最佳实践与维护、测验说明',
        ],
        '通过体系化框架帮助学员建立通用知识结构，便于跨部门协作与对外沟通。建议结合样品实物与测试报告阅读，以获得直观理解并形成可复用的卖点素材。'
    )

    # 3 材料：201/304/316不锈钢、多层复合
    add(
        '材料 | 不锈钢与复合结构',
        [
            '201/304/316差异：镍/钼含量决定耐蚀性能与成本',
            '304应用广；316耐蚀更强适海边/酸性场景；201经济型',
            '多层复合：不锈钢+铝/铜复合，兼顾强度与导热',
            '全复合与复底：受热均匀性与成本的权衡',
        ],
        '不锈钢常见牌号以304最主流，316在耐蚀性上更优，成本也更高。通过与铝/铜复合改善导热与均匀性，复底与全复合各有适用场景，应结合价格段与热效目标选择。'
    )

    # 4 材料：铝/锻压/铸铝
    add(
        '材料 | 铝、锻压与铸铝',
        [
            '锻压铝：片材拉伸/旋压成形，壁薄轻量，效率高',
            '铸铝：可厚壁与复杂造型，保温与稳定性更好',
            '铝合金导热佳，可做硬质阳极或不粘涂层基材',
            '注意变形/翘曲控制与底部结构设计',
        ],
        '铝材具备优异导热与成形性，锻压适合大批量与轻量化，铸铝可实现厚壁与复杂造型。设计时需兼顾平整度、厚度分布与涂层兼容性，以保证热效和耐久。'
    )

    # 5 材料：铸铁/碳钢
    add(
        '材料 | 铸铁与碳钢',
        [
            '铸铁：保温佳、适合煎烤上色；需防锈与开锅养护',
            '碳钢：更轻、导热快；需控温与防锈维护',
            '可涂珐琅或调理层；适配明火与烤箱',
            '注意热胀冷缩与底部平整设计',
        ],
        '铸铁与碳钢有良好热响应和风味表现，但需注意防锈与日常保养。厚重的铸铁保温性更强，碳钢反应更快；结构和底部平整度会直接影响受热均匀和烹饪体验。'
    )

    # 6 材料：铜/其他
    add(
        '材料 | 铜及其他材料',
        [
            '铜：导热极佳，常与不锈钢复合，外层需防氧化',
            '钛、珐琅钢、玻璃盖等辅助材料与配件',
            '成本、重量、外观与维护需求需平衡',
            '不同市场偏好差异：功能、传统与审美',
        ],
        '铜具有卓越导热性但成本高且需维护外观，常与不锈钢复合兼顾卫生与耐久。配件材料如玻璃盖、硅胶件与不锈钢网架等应考虑耐热与合规性，整体优化用户体验。'
    )

    # 7 涂层：PTFE
    add(
        '涂层体系 | PTFE不粘',
        [
            '优点：低摩擦、良好不粘性，易清洁',
            '注意：避免干烧与金属硬器刮擦，控制温度',
            '多层涂覆与基底喷砂/底涂提升附着与耐磨',
            '关注法规合规与原料来源可追溯',
        ],
        'PTFE不粘广泛应用于家用锅具，关键在于基底处理、涂层配方与工艺控制。终端使用需避免干烧与尖锐刮擦，并以温和清洁维护性能，以提升实际寿命与用户满意度。'
    )

    # 8 涂层：陶瓷
    add(
        '涂层体系 | 陶瓷',
        [
            '优点：耐热较高、外观多样',
            '局限：长期不粘性与耐磨性通常弱于优质PTFE',
            '建议：温和清洁、避硬器刮擦、适中火力',
            '关注：与基材的热匹配与附着力',
        ],
        '陶瓷涂层以无机体系为主，耐热较高、色彩丰富，但长期不粘性能可能衰减更快。应重视底材粗化、底涂和烧结曲线，提升附着与耐久，同时提供清晰的使用与保养指引。'
    )

    # 9 涂层：硬质阳极
    add(
        '涂层体系 | 硬质阳极（铝）',
        [
            '通过阳极氧化厚化氧化膜，硬度高、耐蚀佳',
            '可与不粘涂层组合以提升耐磨',
            '需控制色差、膜厚与染色均匀性',
            '注意酸碱腐蚀与清洁方式',
        ],
        '硬质阳极常用于铝锅，形成致密硬膜，提升耐磨耐蚀，可与涂层复合。生产中应监控膜厚、硬度与外观一致性，使用端应避免强酸碱浸泡与粗暴清洁。'
    )

    # 10 使用与保养
    add(
        '涂层使用与保养',
        [
            '首用清洗并预热少量油/水，避免干烧',
            '使用木/硅胶/尼龙铲，避免金属硬器',
            '温和清洁，避免钢丝球与强腐蚀清洁剂',
            '存放干燥通风，防止生锈与异味残留',
        ],
        '清晰的使用与保养指引能显著延长锅具寿命并降低售后。建议在包装、页面与说明书中强调控温、合适工具与清洁方式，并给出典型错误示例以帮助用户避免损伤。'
    )

    # 11 制造：复底/全复合
    add(
        '制造工艺与结构 | 复底与全复合',
        [
            '复底：在锅底复合铝/铜层，成本低、改善热均匀',
            '全复合：全锅壁复合，热均匀更佳，成本更高',
            '复合方式：轧制/爆炸/摩擦焊等（以轧制常见）',
            '关注：脱层风险、厚度均匀性与粘接质量',
        ],
        '复底方案在性价比与性能间平衡，全复合则追求更好的热均匀与响应。设计与工艺需重视界面结合强度与厚度一致性；量产需按批次验证以降低脱层与翘曲风险。'
    )

    # 12 制造：把手连接
    add(
        '制造工艺与结构 | 把手连接',
        [
            '常见方式：铆接、焊接、螺纹/螺钉',
            '关注：握持舒适度、热隔离与可靠性',
            '铆接/焊接外观与清洁性；螺钉防松与可维护性',
            '验证：拉力、扭力与疲劳测试',
        ],
        '把手连接兼顾结构强度与使用舒适度，铆接与焊接外观更一体化，螺钉便于维护更换。需进行机械强度与热隔离验证，避免高温导热烫手与连接松脱问题。'
    )

    # 13 制造：厚度与平整度
    add(
        '制造工艺与结构 | 厚度与平整度',
        [
            '厚度分布影响热响应、重量与强度',
            '底部平整度决定加热接触与电磁识别',
            '控制：成形工艺、热处理与矫平',
            '检验：平整度规、平台量测与烹饪实测',
        ],
        '厚度与平整度是锅具体验的基础，决定热效率与受热均匀性。应在模具与工艺设计阶段规划余量，成形与热处理后进行矫平，并在量产中加入抽检与灶具实测闭环。'
    )

    # 14 制造：电磁适配
    add(
        '制造工艺与结构 | 电磁适配',
        [
            '材料：需具备磁性层（如430不锈钢）',
            '结构：底部厚度与磁通耦合影响加热效率',
            '表面：贴底/复合层均匀无脱层',
            '验证：各种炉具实测升温曲线',
        ],
        '电磁炉加热依赖磁性材料涡流发热，需在底部设计合适磁性层与厚度。均匀的复合与良好的平整度能确保有效加热与低噪声，建议建立多平台灶具的适配验证。'
    )

    # 15 合规：EU—LFGB与(EU)10/2011
    add(
        '合规与认证 | 欧盟：LFGB 与 (EU) 10/2011',
        [
            'LFGB：德国框架法，常见金属、涂层感官与迁移测试',
            '(EU)10/2011：食品接触塑料法规，含SML/OML要求',
            '配套：模拟物、测试条件与温度时间曲线',
            '文件：测试报告、DoC、材料清单与可追溯',
        ],
        '对欧盟市场，LFGB与(EU)10/2011常同时要求。应提供对应材质与工况的迁移测试，明确模拟物与条件；在DoC中列出法规条款、产品识别与报告信息，确保追溯。'
    )

    # 16 合规：US—FDA与Prop 65
    add(
        '合规与认证 | 美国：FDA 与 Prop 65',
        [
            'FDA相关条款：金属迁移与与食品接触材料安全性',
            'Prop 65：致癌/生殖毒性物质暴露警示或低于水平',
            '关注：铅、镉、镍等重金属与特定限制物',
            '建议：清晰标签、合规声明与技术文件',
        ],
        '美国市场需结合FDA相关指南/条款与Prop 65要求，关注重金属与化学物暴露。对潜在风险材料进行材料替代与工艺控制，并确保在包装与页面予以清晰告知。'
    )

    # 17 合规：REACH与文件包/DoC
    add(
        '合规与认证 | REACH 与 DoC样例结构',
        [
            'REACH：SVHC通报、限制物质符合性与供应链沟通',
            '文件包：测试报告、物质清单、图纸BOM、工艺说明',
            'DoC样例：产品识别→法规清单→测试引用→签名/日期',
            '可追溯：批次号、原料来源与变更记录',
        ],
        'REACH涉及化学品注册与限制，需建立供应链合规沟通与SVHC管理。DoC应包含产品识别、适用法规、报告引用与负责人签名，确保客户审计时可快速验证与追溯。'
    )

    # 18 质检：AQL
    add(
        '质检与验收 | AQL抽样',
        [
            '定义：可接受质量限，用于批量抽检判定',
            '要素：样本量、检验水平、AQL值',
            '流程：抽样→检验→判定→复检/放行',
            '结合：关键/次要缺陷分类与记录',
        ],
        'AQL帮助在成本与质量之间平衡，适用于来料、制程与出货阶段。建议明确不良项定义、检验方法与判定标准，并形成台账以便持续改进与供方评估。'
    )

    # 19 质检：关键测试
    add(
        '质检与验收 | 关键测试',
        [
            '涂层：附着/耐磨/耐腐蚀/耐温循环',
            '结构：把手拉力扭力、疲劳、密封可靠性',
            '性能：升温曲线、热均匀性、能效',
            '安全：金属迁移、感官、气味与标签',
        ],
        '关键测试覆盖涂层、结构、性能与安全四大维度。以风险为导向制定测试矩阵，结合认证报告与来料控制，确保稳定量产与一致用户体验。'
    )

    # 20 质检：常见缺陷
    add(
        '质检与验收 | 常见缺陷',
        [
            '外观：划伤、凹坑、色差、指纹与污渍',
            '结构：把手松动、铆钉渗漏、复合脱层',
            '几何：底部翘曲、壁厚不均、密封不良',
            '功能：不粘衰退、磁炉不识别、异响',
        ],
        '常见缺陷既影响外观也影响功能，应在来料、制程和出货三环进行预防与检出。对高风险工序建立过程控制与样件留档，结合客户投诉闭环复盘。'
    )

    # 21 FAQ与话术
    add(
        '买家FAQ与卖点话术（1/2）',
        [
            '如何选材：场景、预算与保养意愿',
            '涂层寿命：遵循使用与清洁建议更耐久',
            '是否适配电磁炉：底部磁性层与平整度',
            '是否可进洗碗机/烤箱：依据结构与材质标注',
        ],
        '对常见问题给出清晰、量化的答复：例如温度范围、兼容炉具、是否可入洗碗机与烤箱。结合客群场景推荐材质与结构，并说明保养注意事项以设定合理预期。'
    )

    # 22 FAQ与话术
    add(
        '买家FAQ与卖点话术（2/2）',
        [
            '卖点表达：受热均匀、易清洁、耐用、安全合规',
            '证据支撑：测试数据、证书要点与报告摘要',
            '页面素材：细节特写、参数图、场景图',
            '服务承诺：质保、备件与交期说明',
        ],
        '卖点需以数据与证据为支撑，例如热均匀性测试、把手强度、迁移测试通过等。页面呈现上建议以图表与特写解释关键差异，配合明确的质保与交付承诺提升信任。'
    )

    # 23 应用场景与选型
    add(
        '应用场景与选型建议',
        [
            '轻量便携：锻压铝+不粘；入门与露营场景',
            '高温煎烤：铸铁/碳钢；重视保温与上色',
            '综合均衡：全复合不锈钢；家用多场景',
            '专业高端：铜复合或厚铝多层；温控敏感',
        ],
        '根据用户场景与预算提供差异化方案。轻量化与易用性面向入门与便携需求，追求风味与煎烤可选铸铁/碳钢，均衡型选择全复合不锈钢，高端专业侧重热响应与精准控温。'
    )

    # 24 页面与素材要点（Alibaba.com）
    add(
        '页面与素材要点（适配Alibaba.com）',
        [
            '首图清晰、规格参数完整、关键词覆盖',
            '工艺与结构拆解图：复合层示意、把手连接',
            '合规与测试要点：LFGB、FDA、REACH等摘要',
            '场景化图片与尺寸对比，下载规格表/DoC模板',
        ],
        '国际站页面应以清晰规格、结构示意与合规证据建立信任。建议提供可下载的规格表与DoC模板，引导买家完成快速筛选与合规评估，提高询盘质量与转化率。'
    )

    # 25 最佳实践与维护
    add(
        '最佳实践与维护',
        [
            '建立变更控制：材料、工艺与供应商',
            '测试与抽检闭环：数据看板与缺陷复盘',
            '用户教育：说明书/页面/视频强化正确使用',
            '备件与售后：把手、盖钮、密封件与质保',
        ],
        '以质量数据驱动持续改进，配合供应链变更控制与来料验证。通过说明书、页面与视频教育用户正确使用与保养，同时提供常用备件与清晰质保条款，降低售后成本。'
    )

    # 26 测验说明
    add(
        '测验说明',
        [
            '完成20道单选题，建议用时15–20分钟',
            '题目覆盖材料、涂层、结构、合规与质检',
            '交叉检查薄弱项，回看对应章节复习',
            '可打印 quiz_20q_zh.md 线下答题',
        ],
        '测验旨在检验关键知识点的理解与应用，请在完成学习后独立作答。遇到不熟悉的概念，返回相应章节复习并记录问题，以便后续在实际项目中举一反三。'
    )

    assert len(slides) == 26, f"需要26页，当前为{len(slides)}页"
    return slides


def add_notes(slide, text: str):
    notes_slide = slide.notes_slide
    tf = notes_slide.notes_text_frame
    tf.clear()
    tf.text = text
    # 调整默认字号（python-pptx不直接支持notes样式，保持默认即可）


def create_pptx(slides: List[Dict], out_path: Path):
    prs = Presentation()
    # 调整默认幻灯片大小（保持默认16:9）

    # 布局索引：0=标题，1=标题+内容，5=标题+内容（不同模板可能略有差异）
    layout_title = prs.slide_layouts[0]
    layout_content = prs.slide_layouts[1]

    for idx, s in enumerate(slides, start=1):
        layout = layout_title if idx == 1 else layout_content
        slide = prs.slides.add_slide(layout)
        # 标题
        slide.shapes.title.text = s['title']
        slide.shapes.title.text_frame.paragraphs[0].font.size = Pt(40 if idx == 1 else 32)

        # 内容（封面也给出要点）
        if layout.shapes and len(slide.placeholders) > 1:
            body = slide.placeholders[1].text_frame
            body.clear()
            for i, b in enumerate(s['bullets']):
                if i == 0:
                    body.text = b
                    body.paragraphs[0].font.size = Pt(18)
                else:
                    p = body.add_paragraph()
                    p.text = b
                    p.level = 0
                    p.font.size = Pt(18)

        # 页脚简单加一行页码
        left = Inches(0.2)
        top = Inches(6.8)
        width = Inches(9.0)
        height = Inches(0.3)
        tx = slide.shapes.add_textbox(left, top, width, height)
        tf = tx.text_frame
        tf.clear()
        p = tf.paragraphs[0]
        p.text = f"第 {idx} / 26 页 | 锅具知识培训"
        p.font.size = Pt(10)
        p.alignment = PP_ALIGN.RIGHT

        # 讲稿备注
        add_notes(slide, s['notes'])

    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_path))


def create_pdf(slides: List[Dict], out_path: Path):
    out_path.parent.mkdir(parents=True, exist_ok=True)

    # 页面与排版
    page_w, page_h = A4  # 595 x 842 pt
    c = canvas.Canvas(str(out_path), pagesize=A4)

    # 尝试使用中文字体
    cn_fallback = register_cn_fonts() or 'Helvetica'

    title_font = cn_fallback
    body_font = cn_fallback
    footer_font = cn_fallback

    # 样式尺寸
    title_size = 20
    body_size = 12
    notes_size = 10
    footer_size = 9

    margin_x = 20 * mm
    y_start = page_h - 30 * mm

    for idx, s in enumerate(slides, start=1):
        # 标题
        c.setFont(title_font, title_size)
        c.drawString(margin_x, y_start, s['title'])

        # 要点
        c.setFont(body_font, body_size)
        y = y_start - 12 * mm
        for b in s['bullets']:
            c.drawString(margin_x, y, f"• {b}")
            y -= 8 * mm

        # 备注
        notes = s['notes']
        c.setFont(body_font, notes_size)
        # 备注多行分段
        max_chars = 36
        wrap_lines = []
        buf = ''
        for ch in notes:
            buf += ch
            if len(buf) >= max_chars or ch == '\n':
                wrap_lines.append(buf.strip())
                buf = ''
        if buf:
            wrap_lines.append(buf.strip())

        y_notes = 35 * mm
        c.drawString(margin_x, y_notes + 8 * mm, '讲稿备注：')
        for line in wrap_lines[:10]:
            c.drawString(margin_x, y_notes, line)
            y_notes -= 6 * mm

        # 页脚
        c.setFont(footer_font, footer_size)
        c.drawRightString(page_w - margin_x, 12 * mm, f"第 {idx} / 26 页 | 锅具知识培训")

        c.showPage()

    c.save()


def main():
    slides = build_slides_data()
    pptx_path = OUT_DIR / 'cookware_training_zh.pptx'
    pdf_path = OUT_DIR / 'cookware_training_zh.pdf'

    create_pptx(slides, pptx_path)
    create_pdf(slides, pdf_path)

    print(f"已生成：{pptx_path}")
    print(f"已生成：{pdf_path}")


if __name__ == '__main__':
    main()
