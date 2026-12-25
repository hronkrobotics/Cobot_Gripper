// The two grippers, grip::RAIL and grip::LINK. All numbers come from the motion files of the CAD: run tools/make_grippers.py after
// every change of the mechanics. Homing measures friction and springs. If the motor turns the other way in your gripper, "direction"
// is wrong: that is opens_with_positive_motor in the motion file.
#pragma once
#include "gripper_tables.h"
