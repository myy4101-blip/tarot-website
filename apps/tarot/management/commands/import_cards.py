"""
management/commands/import_cards.py
===================================
一次性导入完整 78 张韦特塔罗牌数据到数据库。
用法: python manage.py import_cards          # 跳过已存在的
      python manage.py import_cards --reset  # 先清空再重导
"""
from django.core.management.base import BaseCommand
from apps.tarot.models import TarotCard


# ---------- 22 张大阿卡纳 ----------
MAJOR_ARCANA = [
    {'rank': '0', 'id': 'm0', 'name_cn': '愚者', 'name_en': 'The Fool',
     'upright': '象征新的开始，带着天真与勇气启程，眼前一片未知却充满可能。',
     'reversed': '轻率莽撞或犹豫不决，可能因忽视现实细节而踩空。',
     'keywords': ['新的开始', '冒险', '自由', '天真', '启程'], 'yi': '迈出第一步', 'ji': '冲动行事'},
    {'rank': 'I', 'id': 'm1', 'name_cn': '魔术师', 'name_en': 'The Magician',
     'upright': '你拥有实现目标所需的一切资源，意念所至，万物皆可为用。',
     'reversed': '能力尚未准备好，或意志力不够集中，事倍功半。',
     'keywords': ['创造', '意志', '显化', '天赋', '行动'], 'yi': '集中意念做事', 'ji': '好高骛远'},
    {'rank': 'II', 'id': 'm2', 'name_cn': '女祭司', 'name_en': 'The High Priestess',
     'upright': '直觉与潜意识正在发光，学会聆听内心的声音，答案自现。',
     'reversed': '忽视直觉，或被表象迷惑，真相被迷雾遮蔽。',
     'keywords': ['直觉', '神秘', '静观', '潜意识', '智慧'], 'yi': '静下来听自己', 'ji': '急于求成'},
    {'rank': 'III', 'id': 'm3', 'name_cn': '皇后', 'name_en': 'The Empress',
     'upright': '创造力与丰盈之象，事情正以自然、舒展的节奏开花结果。',
     'reversed': '停滞、依赖或过度保护，需要重新与自身连接。',
     'keywords': ['丰收', '创造力', '母性', '滋养', '耐心'], 'yi': '照顾自己/他人', 'ji': '过度干预'},
    {'rank': 'IV', 'id': 'm4', 'name_cn': '皇帝', 'name_en': 'The Emperor',
     'upright': '秩序与权威，你有能力建立规则、掌控局面，稳扎稳打。',
     'reversed': '过于僵化或失去权威，可能在失控边缘。',
     'keywords': ['权威', '秩序', '自律', '稳定', '掌控'], 'yi': '立规矩/做决定', 'ji': '独断专行'},
    {'rank': 'V', 'id': 'm5', 'name_cn': '教皇', 'name_en': 'The Hierophant',
     'upright': '寻求传统、制度或智者的指引，遵从既定路径会让你更稳。',
     'reversed': '反传统，或感到被束缚，需要重新定义自己的道路。',
     'keywords': ['传统', '信仰', '导师', '规范', '传承'], 'yi': '请教有经验的人', 'ji': '盲目从众'},
    {'rank': 'VI', 'id': 'm6', 'name_cn': '恋人', 'name_en': 'The Lovers',
     'upright': '深刻的联结与选择，不管是感情还是理念，都需要发自内心。',
     'reversed': '关系失衡或选择犹豫，价值观出现冲突。',
     'keywords': ['爱情', '选择', '联结', '价值观', '和谐'], 'yi': '真诚沟通', 'ji': '委屈求全'},
    {'rank': 'VII', 'id': 'm7', 'name_cn': '战车', 'name_en': 'The Chariot',
     'upright': '以意志力驾驭对立的力量，前进！目标就在前方。',
     'reversed': '方向混乱或失去控制，需要重新掌舵。',
     'keywords': ['胜利', '意志', '方向', '节奏', '掌控'], 'yi': '锁定目标前进', 'ji': '贪心多线'},
    {'rank': 'VIII', 'id': 'm8', 'name_cn': '力量', 'name_en': 'Strength',
     'upright': '真正的力量不是对抗，而是温柔坚定地引导，你有这份内在的柔刚。',
     'reversed': '自我怀疑或情绪失控，需要与内在的阴影和解。',
     'keywords': ['勇气', '温柔', '耐心', '内在力量', '平衡'], 'yi': '温柔坚持', 'ji': '以暴制暴'},
    {'rank': 'IX', 'id': 'm9', 'name_cn': '隐士', 'name_en': 'The Hermit',
     'upright': '向内求索的时刻，独处中你会找到真正的答案。',
     'reversed': '孤立过度或拒绝帮助，别把自己困得太久。',
     'keywords': ['独处', '内省', '指引', '智慧', '沉静'], 'yi': '给自己一些独处时间', 'ji': '逃避社交'},
    {'rank': 'X', 'id': 'm10', 'name_cn': '命运之轮', 'name_en': 'Wheel of Fortune',
     'upright': '运势正在转动，你无法完全掌控，但可以顺势而为。',
     'reversed': '运气暂时不好或抗拒变化，但轮转永不停歇。',
     'keywords': ['变化', '机缘', '循环', '命运', '转折点'], 'yi': '顺势而为', 'ji': '强扭结果'},
    {'rank': 'XI', 'id': 'm11', 'name_cn': '正义', 'name_en': 'Justice',
     'upright': '真相与公道，事情会按应有的方式被解决，保持客观。',
     'reversed': '不公或偏向，需要重新校准内心的标尺。',
     'keywords': ['公正', '真相', '因果', '决策', '平衡'], 'yi': '按规则来', 'ji': '偏袒自己'},
    {'rank': 'XII', 'id': 'm12', 'name_cn': '倒吊人', 'name_en': 'The Hanged Man',
     'upright': '换个角度看世界，暂停不代表停止，是为了看清全貌。',
     'reversed': '拖延太久或无谓牺牲，该动的时候要动。',
     'keywords': ['暂停', '视角', '牺牲', '领悟', '等待'], 'yi': '停下来换视角', 'ji': '僵住不动'},
    {'rank': 'XIII', 'id': 'm13', 'name_cn': '死神', 'name_en': 'Death',
     'upright': '结束与重生，旧的不去新的不来，告别才能腾出空间。',
     'reversed': '抗拒改变，卡在临界点迟迟不肯松手。',
     'keywords': ['结束', '重生', '蜕变', '放下', '更新'], 'yi': '主动告别旧事物', 'ji': '紧抓不放'},
    {'rank': 'XIV', 'id': 'm14', 'name_cn': '节制', 'name_en': 'Temperance',
     'upright': '找到属于自己的平衡配方，耐心混合，恰到好处。',
     'reversed': '过度或不足，节奏失衡，需要调整剂量。',
     'keywords': ['平衡', '节制', '耐心', '调和', '中道'], 'yi': '慢慢来找到节奏', 'ji': '走极端'},
    {'rank': 'XV', 'id': 'm15', 'name_cn': '恶魔', 'name_en': 'The Devil',
     'upright': '被欲望、恐惧或物质束缚，要看见锁链才能打破它。',
     'reversed': '正在挣脱，但旧习惯还在拉扯。',
     'keywords': ['束缚', '欲望', '诱惑', '阴影', '觉醒'], 'yi': '看清束缚你的东西', 'ji': '沉溺享乐'},
    {'rank': 'XVI', 'id': 'm16', 'name_cn': '高塔', 'name_en': 'The Tower',
     'upright': '旧有的结构突然崩塌，这是解放也是重建的开始。',
     'reversed': '延迟的崩塌，或在废墟中不肯离开。',
     'keywords': ['突变', '崩塌', '觉醒', '解放', '重建'], 'yi': '接受不可避免的变化', 'ji': '硬撑'},
    {'rank': 'XVII', 'id': 'm17', 'name_cn': '星星', 'name_en': 'The Star',
     'upright': '希望与灵感，在风暴之后你看见了那颗指引的星。',
     'reversed': '信念动摇或感到迷茫，重新点亮内心的星。',
     'keywords': ['希望', '灵感', '疗愈', '平静', '指引'], 'yi': '心怀希望', 'ji': '自我否定'},
    {'rank': 'XVIII', 'id': 'm18', 'name_cn': '月亮', 'name_en': 'The Moon',
     'upright': '潜意识涌上来，梦与直觉在告诉你什么，别怕黑暗。',
     'reversed': '迷雾散去，你能看清真实了。',
     'keywords': ['幻想', '潜意识', '情绪', '不安', '边界'], 'yi': '梳理情绪和梦', 'ji': '被幻想骗'},
    {'rank': 'XIX', 'id': 'm19', 'name_cn': '太阳', 'name_en': 'The Sun',
     'upright': '阳光普照，成功、活力、喜悦——尽情绽放吧！',
     'reversed': '暂时的阴天，别因此否定自己的光。',
     'keywords': ['成功', '喜悦', '活力', '光明', '自我'], 'yi': '大胆展现自己', 'ji': '消极退缩'},
    {'rank': 'XX', 'id': 'm20', 'name_cn': '审判', 'name_en': 'Judgement',
     'upright': '一个新的阶段开始，倾听内心的召唤，做出回应。',
     'reversed': '自我怀疑，或迟迟不做出判断。',
     'keywords': ['召唤', '觉醒', '重生', '抉择', '宽恕'], 'yi': '回应内心的召唤', 'ji': '自我审判过度'},
    {'rank': 'XXI', 'id': 'm21', 'name_cn': '世界', 'name_en': 'The World',
     'upright': '圆满达成！一个周期顺利结束，准备好开启下一段旅程。',
     'reversed': '近在眼前的完成还差一步，别松懈。',
     'keywords': ['圆满', '完成', '整合', '旅行', '成就'], 'yi': '庆祝完成', 'ji': '功亏一篑'},
]


# ---------- 小阿卡纳生成元数据 ----------
SUITS = [
    {'suit': 'wands', 'suit_cn': '权杖', 'suit_en': 'Wands', 'element': '火', 'theme': '行动、热情、创造、野心',
     'keywords_base': ['行动', '热情', '灵感', '推动力', '创造']},
    {'suit': 'cups',  'suit_cn': '圣杯', 'suit_en': 'Cups',  'element': '水', 'theme': '情感、关系、直觉、爱',
     'keywords_base': ['情感', '关系', '共情', '爱', '内在']},
    {'suit': 'swords','suit_cn': '宝剑', 'suit_en': 'Swords','element': '风', 'theme': '想法、沟通、冲突、真理',
     'keywords_base': ['思考', '沟通', '真相', '挑战', '勇气']},
    {'suit': 'pentacles','suit_cn': '星币', 'suit_en': 'Pentacles','element': '土', 'theme': '金钱、物质、现实、身体',
     'keywords_base': ['物质', '金钱', '稳定', '技能', '身体']},
]

NUMBERS = [
    {'num': 1, 'rank': 'A', 'cn': '首', 'tag': '新开始',
     'upright_mod': '一个崭新的开始正在孕育，带着纯粹的能量。',
     'reversed_mod': '新想法被推迟或被压抑，尚未显化。'},
    {'num': 2, 'rank': '2', 'cn': '二', 'tag': '平衡',
     'upright_mod': '两种力量需要找到平衡点，可能面临抉择。',
     'reversed_mod': '失衡加剧，犹豫让事情停滞。'},
    {'num': 3, 'rank': '3', 'cn': '三', 'tag': '合作',
     'upright_mod': '团队或关系中的沟通顺畅，小有成果。',
     'reversed_mod': '合作出现分歧，表达不够到位。'},
    {'num': 4, 'rank': '4', 'cn': '四', 'tag': '稳定',
     'upright_mod': '稳定的状态，可能需要固守已有成果。',
     'reversed_mod': '过度保守或安全感被打破，需要调整。'},
    {'num': 5, 'rank': '5', 'cn': '五', 'tag': '动摇',
     'upright_mod': '经历一段困难时期，低谷也是转机的契机。',
     'reversed_mod': '冲突即将结束，但阴影还在。'},
    {'num': 6, 'rank': '6', 'cn': '六', 'tag': '给予',
     'upright_mod': '给予或接受帮助，关系中的流动让人温暖。',
     'reversed_mod': '给予过度或感到被亏欠。'},
    {'num': 7, 'rank': '7', 'cn': '七', 'tag': '评估',
     'upright_mod': '需要仔细评估，别被表象迷惑。',
     'reversed_mod': '拖延太久或做了错误判断。'},
    {'num': 8, 'rank': '8', 'cn': '八', 'tag': '推进',
     'upright_mod': '事情在加速推进，执行力强。',
     'reversed_mod': '仓促或受阻，速度和质量需要平衡。'},
    {'num': 9, 'rank': '9', 'cn': '九', 'tag': '临成',
     'upright_mod': '离目标很近了，坚持住。',
     'reversed_mod': '焦虑或自我怀疑让最后的冲刺变难。'},
    {'num': 10,'rank': '10','cn': '十', 'tag': '完成',
     'upright_mod': '一个周期圆满完成，可以收获了。',
     'reversed_mod': '收尾阶段还有小问题，别大意。'},
]

COURTS = [
    {'rank': 'Pa', 'role_cn': '侍从', 'role_en': 'Page',  'tag': '消息',
     'stage': '消息、新技能、好奇', 'yi': '学习/收集信息', 'ji': '不切实际'},
    {'rank': 'Kn', 'role_cn': '骑士', 'role_en': 'Knight', 'tag': '行动',
     'stage': '行动、热情、冲向目标', 'yi': '快速行动', 'ji': '冲动鲁莽'},
    {'rank': 'Qn', 'role_cn': '王后', 'role_en': 'Queen',  'tag': '内在',
     'stage': '内在、守护、深度连接', 'yi': '滋养/倾听', 'ji': '过度敏感'},
    {'rank': 'Kg', 'role_cn': '国王', 'role_en': 'King',   'tag': '掌控',
     'stage': '掌控、权威、成熟引导', 'yi': '做决定/领导', 'ji': '独断/固执'},
]


def build_minor_num_card(suit, num_info):
    """按花色+数字生成小阿卡纳（A-10）"""
    name_cn = f"{suit['suit_cn']}{'王牌' if num_info['cn'] == '首' else num_info['cn']}"
    en_num_map = {1: 'Aces', 2: 'Twos', 3: 'Threes', 4: 'Fours', 5: 'Fives',
                  6: 'Sixes', 7: 'Sevens', 8: 'Eights', 9: 'Nines', 10: 'Tens'}
    name_en = f"{suit['suit_en'].capitalize()} of {en_num_map[num_info['num']]}"
    return {
        'id': f"{suit['suit'][0]}{num_info['num']}",
        'rank': num_info['rank'],
        'name_cn': name_cn, 'name_en': name_en,
        'upright': f"【{suit['theme']}】{num_info['upright_mod']}",
        'reversed': f"【{suit['theme']}】{num_info['reversed_mod']}",
        'keywords': [suit['suit_cn'], num_info['tag']] + suit['keywords_base'][:3],
        'yi': f"在{suit['suit_cn']}领域{num_info['tag']}",
        'ji': f"回避{suit['suit_cn']}方面的{num_info['tag']}",
    }


def build_minor_court_card(suit, court):
    """按花色+宫廷等级生成小阿卡纳（侍从/骑士/王后/国王）"""
    name_cn = f"{suit['suit_cn']}{court['role_cn']}"
    name_en = f"{court['role_en']} of {suit['suit_en'].capitalize()}s"
    return {
        'id': f"{suit['suit'][0]}{court['rank']}",
        'rank': court['rank'],
        'name_cn': name_cn, 'name_en': name_en,
        'upright': f"你正处在{suit['theme']}的{court['stage']}阶段，或需要这样的能量。",
        'reversed': f"{suit['theme']}方面的{court['role_cn']}能量失衡——{court['yi'].replace('/', '或')}不足或过度。",
        'keywords': [suit['suit_cn'], court['tag']] + suit['keywords_base'][:3],
        'yi': court['yi'],
        'ji': court['ji'],
    }


def build_all_minor():
    minor = []
    for suit in SUITS:
        for n in NUMBERS:
            minor.append(build_minor_num_card(suit, n))
        for c in COURTS:
            minor.append(build_minor_court_card(suit, c))
    return minor


class Command(BaseCommand):
    help = '导入完整 78 张韦特塔罗牌数据'

    def add_arguments(self, parser):
        parser.add_argument('--reset', action='store_true',
                            help='先清空现有牌库再重导')

    def handle(self, *args, **options):
        if options.get('reset'):
            deleted, _ = TarotCard.objects.all().delete()
            self.stdout.write(f'已清空 {deleted} 条记录')

        all_cards = []

        # 22 张大阿卡纳（number = 0 ~ 21）
        for i, card in enumerate(MAJOR_ARCANA):
            all_cards.append(TarotCard(
                number=i,
                card_id=card['id'],
                rank=card['rank'],
                category='major',
                suit='', suit_cn='', element='',
                name_cn=card['name_cn'],
                name_en=card['name_en'],
                upright_meaning=card['upright'],
                reversed_meaning=card['reversed'],
                keywords=card['keywords'],
                yi=card.get('yi', ''),
                ji=card.get('ji', ''),
            ))

        # 56 张小阿卡纳（number = 22 ~ 77）
        minor = build_all_minor()
        for i, card in enumerate(minor):
            suit_info = next(s for s in SUITS if s['suit'][0] == card['id'][0])
            suit_display = {'wands': '权杖', 'cups': '圣杯', 'swords': '宝剑', 'pentacles': '星币'}
            all_cards.append(TarotCard(
                number=22 + i,
                card_id=card['id'],
                rank=card['rank'],
                category='minor',
                suit=suit_info['suit'],
                suit_cn=suit_display[suit_info['suit']],
                element=suit_info['element'],
                name_cn=card['name_cn'],
                name_en=card['name_en'],
                upright_meaning=card['upright'],
                reversed_meaning=card['reversed'],
                keywords=card['keywords'],
                yi=card['yi'],
                ji=card['ji'],
            ))

        # bulk_create：跳过已存在的（按 number 唯一约束）
        created = 0
        skipped = 0
        for card in all_cards:
            _, new = TarotCard.objects.get_or_create(
                number=card.number,
                defaults={
                    'card_id': card.card_id, 'rank': card.rank,
                    'category': card.category, 'suit': card.suit,
                    'suit_cn': card.suit_cn, 'element': card.element,
                    'name_cn': card.name_cn, 'name_en': card.name_en,
                    'upright_meaning': card.upright_meaning,
                    'reversed_meaning': card.reversed_meaning,
                    'keywords': card.keywords,
                    'yi': card.yi, 'ji': card.ji,
                }
            )
            if new:
                created += 1
            else:
                skipped += 1

        self.stdout.write(self.style.SUCCESS(
            f'✅ 完成！新建 {created} 张，跳过 {skipped} 张（已存在）。总计 {len(all_cards)} 张'
        ))
