-- Example. Moves only the gripper. Put your own arm moves where the comments are.

GripperConnect()
GripperActivate()              -- open fingers close first, nothing opens
GripperOpen(70)                -- 10 mm wider than the part

-- arm: go to the part. Teach this pose for the width of the part, see "Fingertips" in the README

GripperClose(60, 20)           -- the part is about 60 mm wide, hold it with 20 N
if GripperHolding() then
  print("holding a part, about " .. math.floor(GripperStatus().mm + 0.5) .. " mm wide")
  -- arm: carry the part
else
  print("nothing between the pads")
end
GripperOpen(70)                -- 10 mm wider than the part
for _, text in ipairs(GripperWarnings()) do print(text) end

-- At the end of the work, and before you switch the robot off:
if GripperPark() then
  print("parked, stays open without power")
else
  print("this gripper cannot park: without power its fingers close, keep hands out")
end
GripperDisconnect()
