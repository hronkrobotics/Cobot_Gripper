// The three grippers, grip::RAIL, grip::LINK and grip::IRIS. All numbers come from the motion files of the CAD: run tools/make_grippers.py after
// every change of the mechanics. Homing measures friction and springs. "direction" says how the face of the motor turns when the hand opens,
// that is opens_clockwise in the motion file. Which way the angle of a motor counts is not in here: the board learns it once, command "direction".
#pragma once
#include "gripper_tables.h"
