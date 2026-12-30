# Simplified Chinese presentation for the bundled RGSS3 scripts.
module LaetitiaCN
  INK = Color.new(53, 31, 18)
  GOLD = Color.new(255, 209, 123)
  IVORY = Color.new(255, 239, 202)
  BLUE = Color.new(147, 209, 255)
  SERIF = ["STZhongsong", "华文中宋", "KaiTi", "SimSun", "Microsoft YaHei"]
  DIFFICULTY = {
    "Easy" => ["游乐场", "简单", "敌人伤害较低，较少抢先出手。", "眩晕、睡眠等效果更可靠，适合想专心看剧情的玩家。"],
    "Classic" => ["伊甸园", "普通", "敌人出手很重，战斗中须时刻留意局势。", "这是默认难度，适合有角色扮演游戏经验的玩家。"],
    "Hard" => ["炼狱庭院", "困难", "敌人出手更快、更狠，不易失手，还能打出暴击。", "适合在生死边缘寻求刺激的玩家。"]
  }
  def self.title(b)
    b.font.name = SERIF
    b.font.size = 24
    b.font.bold = true
    b.font.out_color = Color.new(24, 9, 3, 230)
    b.font.color = IVORY
    b.draw_text(0, 257, 544, 32, $data_system.game_title, 1)
  end
  def self.game_over
    b = Cache.system("GameOver").clone
    b.fill_rect(125,184,294,48, Color.new(0,0,0))
    b.font.name = SERIF
    b.font.size = 38
    b.font.color = IVORY
    b.draw_text(0, 177, 544, 54, "游戏结束", 1)
    b
  end
  def self.buttons
    b = Bitmap.new(672,128)
    b.font.size = 20
    DIFFICULTY.values.each_with_index do |d,i|
      x = i * 224
      [0,96].each do |y|
        active = y > 0
        b.fill_rect(x, y, 224, 32, Color.new(38, 29, 23))
        if active
          b.gradient_fill_rect(x, y, 224, 32, Color.new(100,54,17), Color.new(48,22,9), true)
        end
        b.font.color = active ? GOLD : Color.new(207,171,112)
        b.draw_text(x,y,224,32,"#{d[0]}（#{d[1]}）",1)
        b.draw_text(x+7,y,210,32,"›",0) if active
        b.draw_text(x+7,y,210,32,"‹",2) if active
      end
    end
    b
  end
  def self.difficulty(name)
    b = Bitmap.new(544,416)
    d = DIFFICULTY[name]
    b.font.name = SERIF
    b.font.size = 30
    b.font.color = GOLD
    b.draw_text(0,23,544,46,"选择难度",1)
    b.font.name = Font.default_name
    b.font.size = 19
    b.font.color = IVORY
    b.draw_text(8,284,528,30,d[2],1)
    b.draw_text(8,314,528,30,d[3],1)
    b.font.size = 17
    b.font.color = GOLD
    b.draw_text(0,363,544,28,"↑ ↓  选择　　　　确定键  开始",1)
    b
  end
  def self.destinations
    b = Bitmap.new(282,160)
    b.font.bold = true
    b.font.out_color = Color.new(54,23,6,255)
    [["艾德瓦尔特","草甸"],["艾德瓦尔特","补给站"],
     ["埃尔菲戈特","高塔"],["深渊","庄园"]].each_with_index do |pair,i|
      b.font.size = 17
      b.font.color = GOLD
      b.draw_text(0,40*i,94,21,pair[0],1)
      b.font.size = 15
      b.font.color = IVORY
      b.draw_text(0,40*i+20,94,19,pair[1],1)
    end
    b
  end

  def self.panel(b, x, y, w, h, selected=false)
    c1 = selected ? Color.new(96,59,49) : Color.new(61,30,28)
    c2 = selected ? Color.new(67,38,31) : Color.new(32,13,13)
    b.gradient_fill_rect(x,y,w,h,c1,c2,true)
  end
  HUD_CAPTIONS = {
    "Layout_Command" => [32, 61, "指令"],
    "Layout_Skill" => [4, 42, "技能"],
    "Layout_Item" => [4, 42, "物品"],
    "Layout_Target_Actor" => [490, 48, "我方"],
    "Layout_Target_Enemy" => [485, 53, "敌方"]
  }
  def self.battle_panel(name)
    b = Cache.laetitia_original_hud(name).clone
    b.font.name = Font.default_name
    b.font.italic = false
    b.font.size = 15
    b.font.bold = true
    if name == "Layout_2"
      # The animated meters and numeric sprites are separate from this layer.
      [[65,0,44,"怒气"],[34,46,41,"生命"],[17,76,39,"魔力"]].each do |x,y,w,label|
        b.clear_rect(x,y,w,19)
        b.font.color = label == "魔力" ? BLUE : (label == "生命" ? IVORY : GOLD)
        b.draw_text(x,y,w,18,label,1)
      end
    else
      x,w,label = HUD_CAPTIONS[name]
      b.clear_rect(x,0,w,13)
      panel(b,x,0,w,15,true)
      b.font.color = GOLD
      b.font.size = 14
      b.draw_text(x,0,w,15,label,1)
    end
    b
  end
  def self.tutorial(name)
    b = Cache.laetitia_original_picture(name).clone
    b.font.name = Font.default_name
    b.font.size = 19
    b.font.color = IVORY
    case name
    when "COL"
      b.font.name = SERIF
      b.font.size = 29
      b.font.color = INK
      b.font.outline = false
      b.draw_text(0,80,544,54,$data_system.game_title,1)
    when "Cooking", "CookingMeat"
      meat = name == "CookingMeat"
      panel(b,10,9,524,52)
      if meat
        b.draw_text(16,10,512,25,"精选上好的部位，鲜嫩多汁，入口即化。")
        b.draw_text(16,35,512,25,"可恢复一定的生命和怒气。")
      else
        b.draw_text(16,10,512,25,"一罐腌制的肉类和蔬果。")
        b.draw_text(16,35,512,25,"想养活一支军队，少不了它。")
      end
      ["物品","武器","防具"].each_with_index do |t,i|
        x = 16 + i * 172
        panel(b,x,85,162,22,i==0)
        b.draw_text(x,84,162,24,t,1)
      end
      ["粮食补给","肉","面包"].each_with_index do |t,i|
        y = 132 + i*24
        panel(b,37,y,163,23,i==(meat ? 1 : 0))
        b.draw_text(39,y,155,23,t)
      end
      if meat
        [["生命","魔力","附加","解除"],["怒气","怒气获取"]].each_with_index do |list,i|
          list.each_with_index do |t,j|
            x, y = 254 + 141*i, 131 + j*24
            panel(b,x,y,99,24)
            b.font.color = BLUE
            b.draw_text(x,y,99,24,t)
          end
        end
      else
        panel(b,252,130,150,25)
        b.font.color = BLUE
        b.draw_text(254,130,150,25,"所需材料")
        ["肉","面包","水","牛奶","空罐","多汁苹果"].each_with_index do |t,i|
          y = 155 + i*24
          panel(b,277,y,256,24)
          b.font.color = IVORY
          b.draw_text(280,y,146,24,t)
          b.font.color = GOLD
          b.draw_text(425,y,100,24,"0 / #{[2,2,1,1,2,2][i]}",2)
        end
      end
    when "EndTurn"
      ["结束回合","保存","取消"].each_with_index do |t,i|
        y=172+i*24
        panel(b,205,y,130,24,i==0)
        b.draw_text(210,y,120,24,t)
      end
    when "BuyUnit"
      panel(b,201,15,142,31)
      b.draw_text(201,14,142,32,"部署单位",1)
      ["游侠","战士","软泥娘","蝎人战士"].each_with_index do |t,i|
        x,y=37+i%2*76,178+i/2*24
        panel(b,x,y,71,24,i==0)
        b.draw_text(x,y,71,24,t,1)
      end
      panel(b,201,106,141,77)
      b.font.color = BLUE
      b.draw_text(205,105,134,26,"游侠")
      b.draw_text(205,129,134,24,"移动：4  跳跃：0")
      b.draw_text(205,157,134,25,"技能：")
      panel(b,361,107,143,28)
      panel(b,360,147,145,24)
      b.font.color = IVORY
      b.draw_text(364,107,137,27,"1200 基玛",2)
      b.draw_text(365,146,136,25,"费用：150 基玛")
    when "Order"
      panel(b,282,12,65,25)
      b.draw_text(282,12,65,25,"射术",1)
      panel(b,46,358,34,52)
      b.font.size = 16
      ["生命","魔力","移动"].each_with_index do |label,i|
        b.draw_text(46,358+i*17,34,17,label,1)
      end
      b.font.size = 19
      panel(b,399,374,138,30)
      b.draw_text(399,374,138,30,"威力 35.2%～52.6%",1)
    when "BattleHud"
      b.clear_rect(352,0,118,29)
      b.font.color = GOLD
      b.draw_text(358,0,106,25,"腐化值",2)
    end
    b
  end
end

# The event keeps its original commands. Measure after name and variable expansion.
class Window_Message < Window_Base
  CN_NO_START = /\A[，。！？；：、）】》」』”’…％～%\]]+/
  CN_NO_END = "（【《「『“‘"
  def process_character(c, text, pos)
    if c != "\e" && c != "\n" && c != "\f" && pos[:x] > pos[:new_x]
      w = text_size(c).width
      if c == "[" && text =~ /\A\eI\[\d+\]\]/i
        w += 24 + text_size("]").width
      elsif c == "[" && (key = text[/\A[^\]\e\n]{1,12}\]/])
        w += text_size(key).width
      elsif (punctuation = text[CN_NO_START])
        w += text_size(punctuation).width
      elsif CN_NO_END.include?(c) && !text.empty?
        w += text_size(text[0]).width
      end
      process_new_line(c + text, pos) if pos[:x] + w > contents.width - 2
    end
    super
  end
end

# Use the game's cache and disposal rules for generated text layers.
module Cache
  class << self
    alias laetitia_original_picture picture
    alias laetitia_original_character character
    alias laetitia_original_hud battle_hud
    def laetitia_layer(key)
      @cache ||= {}
      @cache[key] = yield unless include?(key)
      @cache[key]
    end
    def character(filename, hue=0)
      case filename
      when '!$DiffButtons'
        laetitia_layer(:zh_difficulty_buttons) { LaetitiaCN.buttons }
      when '!$Destinations'
        laetitia_layer(:zh_destinations) { LaetitiaCN.destinations }
      else
        laetitia_original_character(filename, hue)
      end
    end
    def battle_hud(filename)
      if filename == "Layout_2" || LaetitiaCN::HUD_CAPTIONS.key?(filename)
        laetitia_layer([:zh_hud,filename]) { LaetitiaCN.battle_panel(filename) }
      else
        laetitia_original_hud(filename)
      end
    end
    def picture(filename)
      if LaetitiaCN::DIFFICULTY.key?(filename)
        laetitia_layer([:zh,filename]) { LaetitiaCN.difficulty(filename) }
      elsif LaetitiaCN::BOOKS.key?(filename) || LaetitiaCN::BESTIARY.key?(filename)
        laetitia_layer([:zh,filename]) { LaetitiaCN.page(filename) }
      elsif %w[Cooking CookingMeat BuyUnit EndTurn Order BattleHud COL].include?(filename)
        laetitia_layer([:zh,filename]) { LaetitiaCN.tutorial(filename) }
      else
        laetitia_original_picture(filename)
      end
    end
  end
end
