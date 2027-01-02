-- OLGA Rail, OLGA Link or OLGA Iris on a Dobot CR arm, controller firmware V3 (DobotStudio Pro).
-- Copy this text into global.lua of a script project. src0.lua shows how to use it.
-- Opening in mm (0 closed, 140 open. OLGA Iris: diameter of a round part, 150 open), speed in mm/s of each finger (10 to 125), force in N on each finger (5 to 100).
-- Home the gripper on a PC first, once after the assembly: cobot-gripper home rail (or link, or iris)
-- Before you switch the robot off or press the stop button on purpose: GripperPark(). Without power the springs close open fingers,
-- only a parked OLGA Link stays open.
-- If the brake on the gripper board is broken, or the board gives no answer for GRIPPER_PATIENCE, these functions switch the tool power off and
-- stop the program. An open hand then closes by its springs, a held part stays in the springs. Nothing here switches the power on again, only
-- a person who starts the program again.

-- numbers, written by make_geometry.py in software/host, do not edit
GRIPPER_ID = 9                 -- Modbus slave id
GRIPPER_COMMAND, GRIPPER_MOVE, GRIPPER_STATUS = 1000, 1100, 2000      -- first registers
GRIPPER_DETAIL, GRIPPER_FLAGS, GRIPPER_TYPE = 2006, 2007, 2014
GRIPPER_RESERVE = 2100         -- heat used in %, waiting opening 0.1 mm, possible force 0.1 N, current of the brake 0.01 A
GRIPPER_STROKES = {140, 140, 150}    -- mm, fully open, by the type in register 2014: 1 Rail, 2 Link, 3 Iris
GRIPPER_WAITS = {90, 140, 12}       -- mm, an empty hand may wait up to here. Link is parked there
GRIPPER_TIPS = {0, 0.9, 1.5, 1.7, 1.6, 1.2, 0.5, -0.5, -2, -3.7, -5.9, -8.6, -11.7, -15.4, -19.7}      -- Link, mm, every 10 mm of opening. Below 0 = nearer to the robot
-- end of numbers

GRIPPER_PATIENCE = 4000        -- ms. A hung board restarts by itself after 2 s and gets 1.5 s to start, so 4 s without an answer is no hiccup
gripper_off = false            -- true after these functions have switched the tool power off

function GripperConnect()
  if gripper_off then
    error("gripper: the tool power was switched off because of a fault. Find the cause, then start the program again")
  end
  SetToolPower(0)              -- V3 firmware: 0 = ON, 1 = OFF. V4 is the other way round.
  ToolAnalogMode(0)            -- pins 1 and 2 are RS485, not analog inputs
  Sleep(1500)                  -- the gripper board starts up
  local err, id = ModbusCreate("127.0.0.1", 60000, GRIPPER_ID, 1)
  if err ~= 0 then             -- all 5 links taken, left over from programs that were stopped
    for i = 0, 4 do
      ModbusClose(i)
    end
    err, id = ModbusCreate("127.0.0.1", 60000, GRIPPER_ID, 1)
  end
  if err ~= 0 then
    error("gripper: ModbusCreate failed, code " .. tostring(err))
  end
  gripper = id
end

function GripperDisconnect()   -- the gripper keeps holding
  ModbusClose(gripper)
end

function GripperPowerOff(text)  -- for faults that cannot wait
  gripper_off = true
  SetToolPower(1)              -- V3 firmware: 1 = OFF. V4 is the other way round.
  error(text)
end

function GripperRead(first, count)      -- asks three times at once, then every 0.2 s
  local start = os and os.time and os.time()      -- whole seconds. Nobody says how long the controller itself waits for an answer
  local try, slept = 0, 0
  while true do
    local r = GetHoldRegs(gripper, first, count, "U16")
    if type(r) == "table" and r[count] and r[count] >= 0 then      -- the guide does not say what comes back without an answer. The TCP commands say -1
      return r
    end
    try = try + 1
    if try >= 3 and (slept >= GRIPPER_PATIENCE or start and os.time() - start > GRIPPER_PATIENCE / 1000) then
      GripperPowerOff("gripper: no reply from the board. The tool power was switched off, look that it is. HANDS AWAY, an open hand closes now. Support the part, only the springs hold it. "
        .. "Leave the power off until you know why: plug, A and B wires, id 9, 115200 baud, or a broken board")
    end
    local pause = try < 3 and 20 or 200
    Sleep(pause)
    slept = slept + pause
  end
end

function GripperStatus()       -- table: ready, going, moving, holding, blocked, fault, mm (nil = not known, activate first)
  local r = GripperRead(GRIPPER_STATUS, 4)
  local byte = math.floor(r[1] / 256)
  local state = math.floor(byte / 16) % 4                -- 0 off, 1 activating, 3 ready
  local contact = math.floor(byte / 64)
  local s = {}
  s.ready = state == 3
  s.going = math.floor(byte / 8) % 2 == 1
  s.moving = state == 1 or (s.ready and s.going and contact == 0)
  s.holding = s.ready and s.going and contact == 2
  s.blocked = s.ready and s.going and contact == 1       -- hit something while opening
  s.fault = math.floor(r[2] / 256) % 16
  if r[4] < 65535 then s.mm = r[4] / 10 end
  return s
end

function GripperBrakeFault()   -- the brake on the gripper board is broken, a resistor there gets very hot
  GripperPowerOff("gripper: BRAKE BROKEN, detail 15. The tool power was switched off, look that it is. Support the part, only the springs hold it. Repair the board")
end

function GripperHelp(s)        -- why the gripper takes no commands. Register 2006 knows more than the fault number
  if s.fault == 0 or s.fault == 7 then
    return "gripper: not activated. The board has just got its power, or it started again. Only the springs hold a part. Call GripperActivate first"
  end
  local detail = GripperRead(GRIPPER_DETAIL, 1)[1]
  if detail == 15 then
    GripperBrakeFault()
  elseif detail == 5 then
    return "gripper: not homed. Home it on a PC: cobot-gripper home rail (or link, or iris)"
  elseif detail == 1 then
    return "gripper: no messages from the motor. Check its plug and the 24 V, then call GripperActivate"
  end
  return "gripper: fault " .. s.fault .. ", detail " .. detail .. ", see the README. Remove the cause, then call GripperActivate"
end

function GripperWait(seconds)  -- also keeps the link alive: after 1.25 s of silence the gripper stops
  for i = 1, seconds * 50 do
    local s = GripperStatus()
    if not s.moving then
      if not s.ready then error(GripperHelp(s)) end
      return s
    end
    Sleep(20)
  end
  error("gripper: not finished in time")
end

function GripperActivate()     -- once after power on. Does not open. A part held by the springs stays held
  local s = GripperStatus()
  if s.ready then
    return s
  end
  SetHoldRegs(gripper, GRIPPER_COMMAND, 3, {0, 0, 0}, "U16")
  SetHoldRegs(gripper, GRIPPER_COMMAND, 3, {256, 0, 0}, "U16")
  return GripperWait(30)
end

function GripperMove(mm, speed, force, width)  -- width of the part: saves time, leave it out if you do not know it
  Sync()                       -- arm moves are queued, Modbus is not: wait for the arm first
  speed, force, width = speed or 60, force or 30, width or 0
  local s = GripperStatus()
  if not s.ready then
    error(GripperHelp(s))
  end
  local most = GRIPPER_STROKES[GripperType()]
  if mm < 0 or mm > most or speed < 10 or speed > 125 or force < 5 or force > 100 or width < 0 or width > most then
    error("gripper: allowed are 0 to " .. most .. " mm, 10 to 125 mm/s, 5 to 100 N")
  end
  local function whole(x) return math.floor(x + 0.5) end
  local goal = {whole(mm * 10), whole(speed), whole(force * 10), whole(width * 10)}
  local taken = false
  for try = 1, 3 do            -- SetHoldRegs does not tell if the gripper got it, so read the goal back
    SetHoldRegs(gripper, GRIPPER_MOVE, 4, goal, "U16")
    local r = GripperRead(GRIPPER_MOVE, 4)
    taken = r[1] == goal[1] and r[2] == goal[2] and r[3] == goal[3] and r[4] == goal[4]
    if taken then break end
  end
  if not taken then
    error("gripper: did not take the move, fault " .. GripperStatus().fault .. ". 8 = too hot to close, wait")
  end
  s = GripperWait(30)
  if s.holding then            -- so far only touched: the force needs up to half a second
    Sleep(500)
    s = GripperWait(30)
  end
  if not s.going then          -- too hot, or the robot was silent for too long
    error("gripper: stopped before the target, fault " .. s.fault)
  end
  if s.blocked then
    error("gripper: hit something while opening")
  end
  return s
end

function GripperOpen(mm)
  return GripperMove(mm or GRIPPER_STROKES[GripperType()], 100, 30)
end

function GripperClose(width, force, speed)
  return GripperMove(0, speed, force, width)
end

function GripperFlags()        -- table of what register 2007 says. Switches the tool power off if the brake is broken
  local word = GripperRead(GRIPPER_FLAGS, 1)[1]
  local function bit(n) return math.floor(word / 2 ^ n) % 2 == 1 end
  if bit(6) then GripperBrakeFault() end
  return {holding = bit(1), lost = bit(2), limited = bit(3), parked = bit(4), warm = bit(5), long = bit(7)}
end

function GripperHolding()      -- true while a part is held, also right after an activation. Ask now and then while you carry it
  if GripperFlags().holding then return true end
  local s = GripperStatus()    -- a board that started again knows of no part, although the springs may hold one
  if not s.ready then error(GripperHelp(s)) end
  return false
end

function GripperReserve()      -- table: heat in %, wait in mm (nil = not homed), force in N possible now (nil = not activated), brake in A
  local r = GripperRead(GRIPPER_RESERVE, 4)
  local s = {heat = r[1], brake = r[4] / 100}
  if r[2] < 65535 then s.wait = math.min(r[2] / 10, GRIPPER_WAITS[GripperType()]) end      -- the register only knows the heat of the motor
  if r[3] < 65535 then s.force = r[3] / 10 end
  return s
end

function GripperWarnings()     -- list of texts for the operator, empty = all is well
  local f, r, s, list = GripperFlags(), GripperReserve(), GripperStatus(), {}
  if f.limited then
    list[#list + 1] = "gripper: less force than asked. This opening, the heat or the supply allow no more"
  end
  if f.warm then
    list[#list + 1] = "gripper: motor warm, " .. r.heat .. " % of the allowed heat. A strong grip slowly gets weaker: hold with less force. A gentle grip on a wide part: hold with more, the motor holds the springs back"
  end
  if f.long then
    list[#list + 1] = "gripper: held for more than half an hour with more force than the plastic or the motor take for hours. Hold with less force"
  end
  if s.ready and not s.moving and not f.holding and not f.parked and r.wait and s.mm and s.mm > r.wait + 3 then
    if GripperType() == 3 then
      list[#list + 1] = "gripper: the empty hand stands open. If its motor driver stops, the springs snap it shut, and the printed teeth can break. For a break call GripperPark"
    else
      list[#list + 1] = "gripper: the motor holds the fingers open and gets warm. For a long break call GripperPark"
    end
  end
  return list
end

function GripperPark()         -- the empty hand goes to where it may wait for ever. true = it also stays open without power
  if GripperFlags().holding then
    error("gripper: a part is held. Put it down first, parking opens the fingers")
  end
  local kind = GripperType()
  if kind ~= 2 then            -- only OLGA Link can park. Without power the fingers of the others close
    local s, wait = GripperStatus(), GRIPPER_WAITS[kind]
    if not s.ready then error(GripperHelp(s)) end
    if s.mm > wait then GripperOpen(wait) end
    return false
  end
  GripperOpen()
  for i = 1, 150 do
    if GripperFlags().parked then return true end
    Sleep(20)
  end
  error("gripper: fully open but it does not stay parked. Without power the fingers close. Look for dirt or wear at the cam")
end

function GripperType()          -- 1 OLGA Rail, 2 OLGA Link, 3 OLGA Iris, 0 not homed
  return GripperRead(GRIPPER_TYPE, 1)[1]
end

function GripperIsLink()
  return GripperType() == 2
end

local function tip(mm)         -- how much farther the tips are than when closed
  local x = math.max(0, math.min(mm / 10, #GRIPPER_TIPS - 1))
  local i = math.min(math.floor(x), #GRIPPER_TIPS - 2)
  return GRIPPER_TIPS[i + 1] + (GRIPPER_TIPS[i + 2] - GRIPPER_TIPS[i + 1]) * (x - i)
end

function GripperTipMove(from, to)
  -- mm that the arm must move along its tool Z while the fingers go from one opening to the other,
  -- so that the fingertips stay at one height. Above 0 = toward the part, below 0 = back
  if not GripperIsLink() then return 0 end
  return tip(from) - tip(to)
end
