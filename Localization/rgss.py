"""Scoped replacements for Laetitia's bundled scripts. Keep resource keys in English."""
import json
import re
import zlib
from rvdata import scripts, HERE

FONTS = '["Microsoft YaHei", "微软雅黑", "SimHei", "SimSun", "VL Gothic"]'
VOCAB = {
    'ShopBuy':'购买','ShopSell':'出售','ShopCancel':'取消','Possession':'持有数量',
    'ExpTotal':'当前经验','ExpNext':'升至下一%s所需经验','SaveMessage':'请选择保存位置','LoadMessage':'请选择要读取的存档',
    'File':'存档','PartyName':'%s的小队','Emerge':'%s出现了！','Preemptive':'%s抢占了先机！',
    'Surprise':'%s遭到突袭！','EscapeStart':'%s试图逃跑！','EscapeFailure':'逃跑失败！',
    'Victory':'%s获得了胜利！','Defeat':'%s战败了。','ObtainExp':'获得%s点经验！',
    'ObtainGold':r'获得%s\\G！','ObtainItem':'获得%s！','LevelUp':'%s的%s升到了%s级！',
    'ObtainSkill':'学会了%s！','UseItem':'%s使用了%s！','CriticalToEnemy':'会心一击！',
    'CriticalToActor':'痛击！','Evasion':'%s躲开了攻击！','MagicEvasion':'%s化解了魔法！',
    'MagicReflection':'%s反弹了魔法！','CounterAttack':'%s发动反击！','Substitute':'%s保护了%s！',
    'BuffAdd':'%s的%s提高了！','DebuffAdd':'%s的%s降低了！','BuffRemove':'%s的%s恢复正常。',
    'ActionFailure':'对%s没有效果！','PlayerPosError':'尚未设置玩家初始位置。','EventOverflow':'公共事件调用次数超出上限。'
}
for side in ('Actor','Enemy'):
    for key,val in {
        'Damage':'%s受到了%s点伤害！','Recovery':'%s的%s恢复了%s点！','Gain':'%s的%s增加了%s点！',
        'Loss':'%s的%s减少了%s点！','Drain':'%s的%s被吸走了%s点！','NoDamage':'%s没有受到伤害！',
        'NoHit':'未命中！%s没有受到伤害！'
    }.items():
        VOCAB[side+key] = val

STRINGS = {
    93: {'Credits':'制作人员'},
    133: {'All Enemies':'全体敌人','All Allies':'全体同伴','All Targets':'全部目标',
          'Random Enemy':'随机敌人','Random Ally':'随机同伴','Random Target':'随机目标'},
    143: {'Volume Settings':'音量设置','BGM':'音乐','BGS':'环境音','SE':'音效','ME':'短曲','Exit':'返回'},
    157: {'Key Items':'重要物品','Items':'物品','Weapons':'武器','Armor':'防具',
          ' S - >  ':' S  ←  ','  < - D  ':'  →  D '},
    164: {'Ingredients':'所需材料','WeaponSmithing':'武器锻造','ArmorSmithing':'防具锻造',
          'Alchemy':'炼金','Blacksmithing':'锻造','Crafting':'制作','Health':'生命','Mana':'魔力',
          'Rage':'怒气','Rage gain':'怒气获取','applies':'附加','removes':'解除','%d out of %d':'%d / %d'},
    168: {'Ã—':'×'},
    179: {'HP':'生命','MP':'魔力',"'A' basic atk":'A　普通攻击',"'S' scroll skills":'S　切换技能',"'X' command menu":'X　指令菜单',
          "'Z' move unit or main menu":'Z　移动单位或打开主菜单','ATK':'攻击','DEF':'防御',
          'Player Turn No. #{@turn_number}':'我方　第#{@turn_number}回合',
          'Enemy Turn No. #{@turn_number}':'敌方　第#{@turn_number}回合',
          '#{@turn.to_s} Turn No. #{@turn_number}':'#{@turn.to_s}　第#{@turn_number}回合'},
    181: {'Miss!':'未命中！','Exp':'经验'},
    182: {'Wait':'待机','Up':'上','Right':'右','Left':'左','Down':'下','MV':'移动','HP':'生命','MP':'魔力',
          'Unit1':'单位一','Unit2':'单位二','Accept':'确认','Reset':'重置','Units':'单位','Done':'完成',
          'Cancel':'取消','End Turn':'结束回合','Save':'保存','Cost: ':'费用：',
          'Move: #{mv} Jump: #{jmp}':'移动：#{mv}  跳跃：#{jmp}','Skills: ':'技能：',
          'Party':'队伍','Unit':'单位','atk ':'攻击','def ':'防御','mat ':'魔攻','mdf ':'魔防','agi ':'敏捷',
          'hit ':'命中','evasion ':'闪避','mag evasion ':'魔法闪避','hp regen ':'生命再生','mp regen ':'魔力再生',
          'mag reflect ':'魔法反射','atk dmg rate ':'物伤倍率','mag dmg rate ':'魔伤倍率',
          'skill':'技能','atk':'攻击','item':'物品','move':'移动','jump':'跳跃',
          'Pw: #{sign}#{min}% - #{sign}#{max}%  ':'威力 #{sign}#{min}%～#{sign}#{max}%',
          'Organize Items':'整理物品','Select the items to give to #{@actor.name}':'选择交给#{@actor.name}的物品',
          'Choose items to take from #{@actor.name}':'选择从#{@actor.name}取回的物品','Unit Deployment':'部署单位'}
}
POPUPS = {'DRAIN':'吸取','CRITICAL!':'暴击！','MISS':'未命中','EVADE!':'闪避！','NULL':'无效',
          'FAILED':'失败','WEAKPOINT':'弱点','RESIST':'抵抗','IMMUNE':'免疫','ABSORB':'吸收',
          '-%s MP':'-%s 魔力','+%s MP':'+%s 魔力','-%s TP':'-%s 怒气','+%s TP':'+%s 怒气',
          '%s\x81{':'%s↑','%s\x81|':'%s↓'}
TACTICAL = {'Move':'移动','Attack':'攻击','Defend':'防御','Skill':'技能','Status':'状态',
            'Turn':'转向','Victory!':'胜利！','Failure!':'战败！'}


def change(text, old, new):
    if old not in text:
        raise ValueError(f'Script text not found: {old!r}')
    return text.replace(old,new)


def quoted(text, pairs, quote='"'):
    for old,new in pairs.items():
        text = change(text,quote+old+quote,quote+new+quote)
    return text


def localize_scripts(f, names, actor_names, nicknames, units):
    # The tactical script also uses class names as keys, not just battlers.
    tactical = {key: names[key] for key in (
        'Ranger', 'Warrior', 'Goo Girl', 'Girtablilu', 'Alraune*', 'Harpy*', 'Mage',
        'Paladin', 'Bowman', 'Priest', 'Crusader', 'Wisp', 'Soldier', 'SteamTank'
    )}
    for i,name,blob,original in scripts(f):
        text = original
        if i in STRINGS:
            text = quoted(text,STRINGS[i])
        if i == 1:
            for key,val in VOCAB.items():
                text,count = re.subn(r'(?m)^(\s*'+key+r'\s*=\s*)"[^"]*"',lambda m:m[1]+'"'+val+'"',text)
                if count!=1:
                    raise ValueError(key)
        elif i == 39:
            text = change(text, 'result = (actor.name == @params[3])',
                          'result = (actor.name == @params[3] || actor.name == LaetitiaCN::ALIASES[@params[3]])')
        elif i == 77:
            text = change(text,'text_size($game_system.japanese? ? "あ" : "A").width','text_size("名").width + 1')
        elif i == 79:
            text = change(text,'text_size(s).width','text_size(convert_escape_characters(s.is_a?(Array) ? s[0] : s)).width')
        elif i == 82:
            text = change(text,'convert_escape_characters($game_message.all_text)',
                          r'convert_escape_characters($game_message.all_text).sub(/\n+\z/, "")')
        elif i == 93:
            text = change(text,'(Graphics.height * 1.6 - height) / 2','Graphics.height - height - 10')
        elif i == 100:
            text = change(text, 'draw_game_title if $data_system.opt_draw_title',
                          'LaetitiaCN.title(@foreground_sprite.bitmap)')
        elif i == 117:
            text = change(text,'Cache.system("GameOver")','LaetitiaCN.game_over')
        elif i == 129:
            text = change(text,'NAME_FONT_NAME = "Georgia"','NAME_FONT_NAME = '+FONTS)
            text = change(text,'NAME_FONT_ITALIC = true','NAME_FONT_ITALIC = false')
        elif i == 135:
            text = change(text, '["arial", "Arial", "Courier New"]', FONTS)
            text = re.sub(r'(MESSAGE_WINDOW_FONT_SIZE\s*=\s*)24',r'\g<1>21',text)
        elif i == 136:
            before,after = text.split('    DEFAULT = ["VL Gothic", "Verdana", "Arial", "Courier"]',1)
            text = quoted(before,POPUPS)+'    DEFAULT = '+FONTS+after
        elif i == 144:
            pages = ['塞蕾丝特莉安玛娜盖娅山鲁佐德女武神天使星月夜雪花风雨林云白青紫红蓝黑光影梦空明心优小夏秋春冬夕霜兰灵音羽铃樱美香雅诗丽娜琳亚拉菲诺瑞卡艾伊露西亚芙萝莎妮叶可儿洛尔米爱',
                     '苏王李陈张刘赵周吴徐唐陆叶萧秦顾沈温江夏东方南北西宁千一九零七流清珑玉锦熙柔晴朝雾瞳海沙华焰冰火水雷龙剑舞绫悠遥真梅桃蕊若珊竹彩依静希瑶凛羽蓝蔷薇凌璃瞳眠星空悠然']
            pages = [list(dict.fromkeys(p)) for p in pages]
            cn = []
            for page in pages:
                more = '晓晚茜岚梦川雨姬莲央尘露英翎圆团团子羽澪葵橘音里茉杏果玥君泽森音雪玲星愿'
                chars = list(dict.fromkeys(page+list(more)))[:86]+['·','«','翻页','确定']
                assert len(chars)==90
                cn.append(json.dumps(chars,ensure_ascii=False))
            text = change(text,"'«','-','OK'","'«','翻页','确定'")
            text = change(text,'return [CUSTOM1]','return CN_PAGES')
            text = change(text, 'def table', 'CN_PAGES = ['+', '.join(cn)+', CUSTOM1]\n  def table')
        elif i == 145:
            text = re.sub(r'(?m)^(\s*)"([^"]+)"(\s*=>\s*\[)',
                          lambda m:m[1]+'"'+('坚毅的守护者' if m[2]=='Stalwart Defender' else names[m[2]])+'"'+m[3],text)
        elif i == 169:
            text = change(text,'TIMER_FONT = "Bradley Gratis"','TIMER_FONT = '+FONTS)
        elif i == 179:
            text = quoted(text,TACTICAL,"'")
        elif i == 180:
            text = quoted(text, tactical)
        elif i == 185:
            text = change(text,'["Bradley Gratis"]',FONTS)
            text = change(text,'Font.default_size = 22','Font.default_size = 20')
            data = ''
            for key,pairs in (('ALIASES',actor_names),('NICKNAMES',nicknames),('UNITS',units | tactical)):
                data += key+' = {'+', '.join(json.dumps(k,ensure_ascii=False)+' => '+json.dumps(v,ensure_ascii=False) for k,v in pairs.items())+'}\n'
            components = ('ui.rb','books.rb','bestiary.rb','saves.rb')
            overlay = '\n'.join((HERE/part).read_text(encoding='utf8') for part in components)
            code = 'module LaetitiaCN\n'+data+'end\n'+overlay+'\n'
            text = change(text,'rgss_main { SceneManager.run }',code+'\nrgss_main { SceneManager.run }')
        if text != original:
            f.set(blob,zlib.compress(text.encode('utf8'),9))
