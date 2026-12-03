"""
readings/interpretation.py —— Python 版本地塔罗解读引擎
从原始 JS 版本 interpretation.js 移植而来
"""
import random
import time


# ---------- 主题 ----------
THEMES = [
    {'key': 'love',  'label': '感情', 'emoji': '💕'},
    {'key': 'study', 'label': '学业', 'emoji': '📖'},
    {'key': 'work',  'label': '工作', 'emoji': '💼'},
    {'key': 'self',  'label': '自我', 'emoji': '🌱'},
    {'key': 'other', 'label': '其他', 'emoji': '❓'},
]

# 主题 → 关键词滤镜
THEME_FILTERS = {
    'love': {
        '起点': '一段关系或互动的萌芽', '平衡': '感情中的天平需要校准',
        '合作': '双方的配合与共识', '稳定': '稳固的情感地基',
        '动摇': '关系里出现了裂痕', '给予': '关系中的付出与接纳',
        '评估': '审视这段感情值不值得', '推进': '关系在加速升温',
        '临成': '感情即将进入新阶段', '完成': '关系到达一个里程碑',
        '行动': '大胆去表达或推进关系', '情感': '感受和情绪',
        '选择': '关于关系的重要决定', '挑战': '感情里的考验',
        '新开始': '感情翻开新的一页', '等待': '在感情里需要耐心',
        '直觉': '关于TA的直觉判断',
    },
    'study': {
        '起点': '学习新东西的开始', '平衡': '学习与休息的节奏',
        '合作': '组队、交流、互助', '稳定': '扎实的基础和习惯',
        '动摇': '心态或进度出了问题', '给予': '分享知识、帮助同学',
        '评估': '复盘、自测、查漏补缺', '推进': '进度在加快',
        '临成': '考试或项目临近交付', '完成': '阶段性目标达成',
        '行动': '执行力和专注力', '思考': '思维方式和认知',
        '沟通': '请教和讨论', '真相': '找到自己的薄弱点',
        '新开始': '学习路径的新方向', '等待': '需要沉下心来积累',
    },
    'work': {
        '起点': '新项目或新岗位的开始', '平衡': '工作与生活的平衡',
        '合作': '团队协作、跨部门配合', '稳定': '稳固的职场地位',
        '动摇': '职场中的变数或摇摆', '给予': '在职场中贡献价值',
        '评估': '复盘、做决策', '推进': '项目在加速',
        '临成': 'KPI 即将达成', '完成': '一个项目/周期收尾',
        '行动': '果断执行', '思考': '策略和决策',
        '沟通': '汇报、对齐、争取资源', '真相': '看清职场中的真实情况',
        '新开始': '职业转型或新机会', '等待': '时机未到，先准备',
    },
    'self': {
        '起点': '自我探索的新起点', '平衡': '内在的和谐与均衡',
        '合作': '和外界的健康互动', '稳定': '内在的安稳和笃定',
        '动摇': '内心的波动和迷茫', '给予': '接纳自己的同时付出',
        '评估': '自我审视和反思', '推进': '在某个方向快速成长',
        '临成': '内在的成长即将显现', '完成': '一个成长周期结束',
        '行动': '对自己负责的行动', '直觉': '聆听内心的声音',
        '情感': '允许情绪流动', '真相': '看见真实的自己',
        '新开始': '人生新阶段', '等待': '给自己时间疗愈',
    },
    'other': {},
}

# 牌位模板
POSITION_TEMPLATES = {
    'past': {
        'cn': '过去',
        'up': '「{card}」出现在过去，是一个关于{focus}的能量。{keyword}的种子在那时已经种下，构成了你此刻的底色。',
        'rev': '「{card}」以逆位出现在过去，关于{focus}，有些事情没能顺畅完成，那份未竟之力至今仍在影响你。',
    },
    'present': {
        'cn': '现在',
        'up': '「{card}」正位在现在，{focus}的能量正在充分流动。这张牌在告诉你：{meaning}',
        'rev': '「{card}」逆位在现在，像一面镜子。{focus}方面需要调整方向，{meaning}',
    },
    'future': {
        'cn': '未来',
        'up': '「{card}」正位在未来，关于{focus}，这是一个有希望的信号。当下的行动正在把你推向这个方向。',
        'rev': '「{card}」逆位在未来——不是"不好的预兆"，而是一张警告牌。如果沿着当前的路走下去，可能遇到这个结果，是时候重新选择了。',
    },
    'single': {
        'cn': '指引',
        'up': '「{card}」是这次抽牌的指引。关于{focus}，{meaning}',
        'rev': '「{card}」逆位是这次抽牌的提醒。关于{focus}，{meaning}',
    },
}

# 三种句式轮换
SYNTAX_TEMPLATES = {
    'causal': {
        'label': '因果式',
        'build': lambda readings, theme: (
            f"{readings[0]['card_name']}埋下的因，在{readings[1]['card_name']}中显化，"
            f"而{readings[2]['card_name']}则告诉你当下的选择会结出什么果。"
            f"这不是命运的剧本，而是你的过去如何影响现在、现在又如何决定未来的图景。"
        ),
    },
    'tension': {
        'label': '张力式',
        'build': lambda readings, theme: (
            f"{readings[0]['card_name']}和{readings[2]['card_name']}之间形成了一股张力——"
            f"过去的惯性拉着你，未来的可能性推着你。而{readings[1]['card_name']}正站在中间，"
            f"提醒你：此刻就是做选择的时刻。"
        ),
    },
    'advice': {
        'label': '建议式',
        'build': lambda readings, theme: (
            f"从{readings[0]['card_name']}到{readings[1]['card_name']}再到{readings[2]['card_name']}，"
            f"这组牌其实是在给你一份建议：你需要{readings[1]['yi']}，避免{readings[1]['ji']}，"
            f"并且勇敢地迈向{readings[2]['keywords'][0] if readings[2]['keywords'] else '新的一步'}。"
        ),
    },
}

ACTION_ANCHORS = {
    'love':  ['今天跟TA说一句真心话', '写一封简短的信', '约TA去你们第一次见面的地方'],
    'study': ['每天复盘 15 分钟', '找一个同学一起讨论', '列一个本周学习清单'],
    'work':  ['给上司发一条简短的进展汇报', '找同事聊一聊他的近况', '列三个本周必须完成的任务'],
    'self':  ['今天独处 30 分钟写日记', '关掉手机散 20 分钟步', '写三件今天让你感恩的小事'],
    'other': ['今天做一件让自己开心的事', '整理一下最近的思绪', '给一个朋友发个问候'],
}


def _get(card, key, default=None):
    """安全获取 card 的属性或字典值，兼容 dict 和 model instance"""
    if isinstance(card, dict):
        return card.get(key, default)
    return getattr(card, key, default)


def interpret_single_card(card, position_key, theme_key='self'):
    """生成单张牌解读（兼容 dict 和 Django model）"""
    tpl = POSITION_TEMPLATES.get(position_key)
    if not tpl:
        return ''

    filters = THEME_FILTERS.get(theme_key, THEME_FILTERS['self'])
    is_rev = bool(_get(card, 'is_reversed', False))
    meaning = _get(card, 'reversed_meaning' if is_rev else 'upright_meaning', '')

    # 找焦点词
    keywords = _get(card, 'keywords', []) or []
    keyword = keywords[0] if keywords else '某个方面'
    focus = filters.get(keyword, keywords[0] if keywords else '当前的处境')

    name_cn = _get(card, 'name_cn', '这张牌')
    tpl_text = tpl['rev'] if is_rev else tpl['up']
    return tpl_text.format(card=name_cn, focus=focus, meaning=meaning, keyword=keyword)


def synthesize_interpretation(cards, positions, theme_key='self'):
    """
    生成综合解读（多张牌）
    cards: list of card dicts [{name_cn, is_reversed, keywords, yi, ji, ...}]
    positions: list of position keys ['past', 'present', 'future']
    """
    ordered = []
    for i, pos_key in enumerate(positions):
        c = cards[i]
        ordered.append({
            'card_name': _get(c, 'name_cn', ''),
            'yi': _get(c, 'yi', '') or '',
            'ji': _get(c, 'ji', '') or '',
            'keywords': _get(c, 'keywords', []) or [],
        })

    # 三种句式轮换（按时间戳模 3）
    style_idx = int(time.time()) % 3
    style_keys = list(SYNTAX_TEMPLATES.keys())
    style_key = style_keys[style_idx]
    style_label = SYNTAX_TEMPLATES[style_key]['label']
    text = SYNTAX_TEMPLATES[style_key]['build'](ordered, theme_key)

    anchors = ACTION_ANCHORS.get(theme_key, ACTION_ANCHORS['other'])
    action = random.choice(anchors)

    return {
        'style_name': style_label,
        'text': text + f"\n\n💡 今天可以试试：{action}。",
        'action': action,
    }


def why_today(card, date_str):
    """今日牌的"为什么"说明"""
    seed_sum = sum(ord(c) for c in date_str) % 78
    return (
        f"今天是 {date_str}，宇宙用一个古老的算法算出了这张牌——"
        f"它不是随机的巧合，而是今天的能量底色。让它给你一点指引，但选择权始终在你手中。"
    )


def build_result_text(ctx):
    """把一次占卜结果拼成纯文本（用于复制）"""
    question = ctx.get('question', '')
    theme_label = ctx.get('theme_label', '')
    spread_label = ctx.get('spread_label', '')
    cards = ctx.get('cards', [])
    card_readings = ctx.get('card_readings', [])
    final_text = ctx.get('final_text', '')

    out = '🌙 月相塔罗 · 占卜结果\n\n'
    if question:
        out += f'💬 问题：{question}\n'
    out += f'🎯 主题：{theme_label} | 📐 阵型：{spread_label}\n\n'

    for i, r in enumerate(card_readings):
        c = cards[i] if i < len(cards) else {}
        out += f"━━━ {r.get('pos_cn', '')} ━━━\n"
        ori = '逆位' if c.get('is_reversed') else '正位'
        out += f"🃏 {c.get('name_cn', '')}（{c.get('name_en', '')}）· {ori}\n"
        kws = c.get('keywords', [])
        if kws:
            out += f"🔑 {' · '.join(kws)}\n"
        out += f"{r.get('text', '')}\n\n"

    if final_text:
        out += f'━━━ 综合解读 ━━━\n{final_text}\n\n'
    out += '⚠️ 内容仅供娱乐，不构成任何建议。'
    return out
