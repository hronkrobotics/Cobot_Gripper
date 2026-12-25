#include "geometry.h"

#include "util.h"

namespace cg {
namespace geo {

using namespace params;
constexpr float RACK_EFFICIENCY = 0.9f;  // gear mesh and link bearings, same value as the design spec

float linkAngle(float s) { return THETA_CLOSED + s / SECTOR_RADIUS; }

float openingFromTravel(float s) { return 2.0f * (PIVOT_X + LINK * sinf(linkAngle(s)) - PAD_TO_PIN); }

float travelFromOpening(float mm) {
  const float x = clamp((mm * 0.5f + PAD_TO_PIN - PIVOT_X) / LINK, -0.99f, 0.99f);
  return (asinf(x) - THETA_CLOSED) * SECTOR_RADIUS;
}

float gain(float s) { return 2.0f * LINK * cosf(linkAngle(s)) / SECTOR_RADIUS; }

float padForce(float thrust, float s) { return RACK_EFFICIENCY * thrust / gain(s); }

float thrustForPad(float force, float s) { return force * gain(s) / RACK_EFFICIENCY; }

}  // namespace geo
}  // namespace cg
