module LaetitiaCN
  # Saved maps own their event pages. Patch only text in the existing command
  # objects so running interpreters, switches and event positions stay intact.
  TEXT_FIELDS = {102=>0, 320=>1, 324=>1, 401=>0, 402=>1, 405=>0}
  def self.localize_map(map, id)
    local = load_data(sprintf("Data/Map%03d.rvdata2", id))
    map.display_name = local.display_name
    map.events.each do |key, event|
      source = local.events[key]
      next unless source && source.pages.size == event.pages.size
      event.name = source.name if UNITS[event.name] == source.name
      event.pages.each_with_index do |page, i|
        commands = source.pages[i].list
        next unless commands.size == page.list.size
        page.list.each_with_index do |cmd, j|
          other = commands[j]
          next unless cmd.code == other.code && cmd.indent == other.indent
          field = TEXT_FIELDS[cmd.code]
          if cmd.code == 355 || cmd.code == 655
            # Script-driven choices have the caption in a Ruby array literal.
            field = 0 if other.parameters[0] =~ /\A(?:@get_choices = )?\["/
          end
          cmd.parameters[field] = other.parameters[field] if field
        end
      end
    end
  end
end

# Era saves a copy of its template map and indexes the units by name.
class TB_DataSave
  def laetitia_localize_units
    return unless @tact_battle
    names = LaetitiaCN::UNITS
    LaetitiaCN.localize_map(@map, TM::Defaults::EventMap)
    @events.each_value do |ev|
      ev.event.name = names.fetch(ev.event.name, ev.event.name)
      unit = ev.battler
      unit.instance_variable_set(:@original_name, unit.enemy.name) if unit.is_a?(Game_Enemy)
    end
    indexes = @units.values.map { |team| team[:amount] }
    indexes << @unit_ev_data
    indexes.each do |index|
      index.keys.each do |name|
        index[names[name]] = index.delete(name) if names.key?(name)
      end
    end
    @unit_queue.each { |row| row[0] = names.fetch(row[0], row[0]) }
  end
end

module DataManager
  # Only default names should change. A player may have deliberately named the
  # protagonist after another character, even when playing in Chinese.
  CUSTOM_NAMES = {
    1 => ["Valkyrie", "Celeste"], 2 => ["Riliane"], 3 => ["Celeste"],
    7 => ["Scheherazade"], 25 => ["LoverName", "Riliane", "Gaia", "Malayna", "Malice"],
    93 => []
  }
  class << self
    alias laetitia_extract_save_contents extract_save_contents
    def extract_save_contents(contents)
      laetitia_extract_save_contents(contents)
      actors = $game_actors.instance_variable_get(:@data).compact
      return unless actors.any? { |a| LaetitiaCN::NICKNAMES.key?(a.nickname) }
      actors.each do |actor|
        defaults = CUSTOM_NAMES[actor.id]
        if !defaults || defaults.include?(actor.name)
          actor.name = LaetitiaCN::ALIASES.fetch(actor.name, actor.name)
        end
        actor.nickname = LaetitiaCN::NICKNAMES.fetch(actor.nickname, actor.nickname)
      end
      # For a different game revision VX Ace reloads the map itself.
      if $game_system.version_id == $data_system.version_id && $game_map.map_id > 0
        LaetitiaCN.localize_map($game_map.map, $game_map.map_id)
        $game_system.tb_state.laetitia_localize_units if $game_system.tb_state
      end
    end
  end
end
