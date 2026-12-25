// Exact linkage equations. s is the rack travel in mm: 0 with standard fingers closed, RACK_TRAVEL fully open.
#pragma once
#include "gripper_params.h"

namespace cg {
namespace geo {

float linkAngle(float s);                 // rad from the tool axis
float openingFromTravel(float s);         // mm between the pads of standard fingers
float travelFromOpening(float mm);
float gain(float s);                      // mm of opening per mm of rack
float padForce(float thrust, float s);    // N on each pad from the thrust of the screw nut
float thrustForPad(float force, float s);

}  // namespace geo
}  // namespace cg
