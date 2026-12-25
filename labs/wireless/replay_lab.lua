-- replay_lab.lua: a Wireshark post-dissector for the wireless lab captures.
-- It remembers the highest frame or message counter seen from each sender and marks any packet whose counter does not go up.
-- Load it with:  tshark -X lua_script:replay_lab.lua -r capture.pcap     (or put it in Wireshark's personal plugins folder)
local lab = Proto("replaylab", "Wireless replay lab")
local f_counter = ProtoField.uint32("replaylab.counter", "Counter")
local f_sender  = ProtoField.string("replaylab.sender", "Sender")
local f_high    = ProtoField.int32("replaylab.highest", "Highest counter seen before from this sender")
local f_replay  = ProtoField.bool("replaylab.replay", "Counter did not go up")
local e_replay  = ProtoExpert.new("replaylab.replay_expert", "Counter did not go up: replay, or a sender that reset its counter",
                                  expert.group.SECURITY, expert.severity.WARN)
lab.fields = { f_counter, f_sender, f_high, f_replay }
lab.experts = { e_replay }

-- one source of (sender, counter) per protocol: the Wireshark field that holds each
local zb_ctr, zb_src   = Field.new("zbee.sec.counter"), Field.new("zbee_nwk.src")
-- tshark 4.2 names the Thread MLE counter wpan.aux_sec.frame_counter. tshark 5.0 names it mle.aux_sec.frame_counter.
-- Field.new fails when that tshark has no field of that name, so each name is tried on its own.
local function field(name)
    local ok, f = pcall(Field.new, name)
    if ok then return f end
    return nil
end
local function field_value(f)
    if not f then return nil end
    return f()
end
local mle_ctr_wpan, mle_ctr_mle, mle_src = field("wpan.aux_sec.frame_counter"), field("mle.aux_sec.frame_counter"), field("wpan.src64")
local lw_ctr, lw_addr, lw_type = Field.new("lorawan.fhdr.fcnt"), Field.new("lorawan.fhdr.devaddr"), Field.new("lorawan.mhdr.ftype")
local mt_ctr, mt_sess, mt_src = Field.new("matter.message.counter"), Field.new("matter.message.session_id"), Field.new("ipv6.src")

-- Matter is not on a registered port in Wireshark 4.2: tell it to decode UDP port 5540 as Matter (the same as Analyze, Decode As)
pcall(function() DissectorTable.get("udp.port"):add(5540, Dissector.get("matter")) end)

local highest = {}     -- sender -> highest counter accepted so far
local verdicts = {}    -- packet number -> result, so that clicking a packet again does not change the state

local function find(pinfo)
    if zb_ctr() then return "zigbee " .. tostring(zb_src()), zb_ctr().value end
    if lw_ctr() then                                -- LoRaWAN keeps one counter per device and direction: message types 3 and 5 are downlinks
        local down = lw_type().value == 3 or lw_type().value == 5
        return "lorawan " .. tostring(lw_addr()) .. (down and " downlink" or " uplink"), lw_ctr().value
    end
    local mle_ctr = field_value(mle_ctr_wpan) or field_value(mle_ctr_mle)
    local mle_sender = field_value(mle_src)
    if mle_ctr and mle_sender then return "thread " .. tostring(mle_sender), mle_ctr.value end
    if mt_ctr() then return "matter session " .. tostring(mt_sess()) .. " from " .. tostring(mt_src()), mt_ctr().value end
end

function lab.dissector(buffer, pinfo, tree)
    if not pinfo.visited then                       -- the first pass runs in packet order: only then may the state change
        local sender, counter = find(pinfo)
        if sender then
            local before = highest[sender]
            verdicts[pinfo.number] = { sender = sender, counter = counter, before = before, replay = before ~= nil and counter <= before }
            if before == nil or counter > before then highest[sender] = counter end
        end
    end
    local v = verdicts[pinfo.number]
    if not v then return end
    local t = tree:add(lab, "Wireless replay lab")
    t:add(f_sender, v.sender)
    t:add(f_counter, v.counter)
    if v.before then t:add(f_high, v.before) end
    local r = t:add(f_replay, v.replay)
    if v.replay then
        r:add_proto_expert_info(e_replay)
        pinfo.cols.info:append("  [counter " .. v.counter .. " did not go up]")
    end
end
register_postdissector(lab)
