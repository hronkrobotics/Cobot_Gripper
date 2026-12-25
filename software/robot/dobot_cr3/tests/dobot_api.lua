-- Stand-ins for the DobotStudio Pro functions, for tests on a PC.
-- Every call goes to test_lua.py as one line "CALL name arg arg" and the answer comes back as one line.
local function call(name, ...)
  local line = {"CALL", name}
  for _, v in ipairs({...}) do
    line[#line + 1] = type(v) == "table" and table.concat(v, ",") or tostring(v)
  end
  io.write(table.concat(line, " "), "\n")
  io.flush()
  local values = {}
  for word in io.read("*l"):gmatch("%S+") do values[#values + 1] = tonumber(word) end
  return values
end

function ModbusCreate(...) local r = call("ModbusCreate", ...) return r[1], r[2] end
function GetHoldRegs(...) return call("GetHoldRegs", ...) end
function SetHoldRegs(...) call("SetHoldRegs", ...) end
function ModbusClose(...) return call("ModbusClose", ...)[1] end
function SetToolPower(...) call("SetToolPower", ...) end
function ToolAnalogMode(...) call("ToolAnalogMode", ...) end
function Sleep(...) call("Sleep", ...) end
function Sync() call("Sync") end

for i = 1, #arg do dofile(arg[i]) end
io.write("DONE\n")
