// Generated from mechanical/design/params.py by tools/gen_params.py. Do not edit.
// Lengths in mm, angles in rad.
#pragma once

namespace cg {
namespace params {

constexpr float STROKE = 140.0f;            // pad to pad, fully open
constexpr float LINK = 84.0f;               // driver link, pin to pin
constexpr float PAD_TO_PIN = 23.0f;         // pad plane to driver tip pin
constexpr float SECTOR_RADIUS = 26.0f;      // pitch radius of the sector gear
constexpr float PIVOT_X = 42.0f;            // driver pivot from the centre line
constexpr float THETA_CLOSED = -0.228165f;    // link angle from the tool axis
constexpr float THETA_OPEN = 0.65246f;
constexpr float RACK_TRAVEL = 22.896248f;      // closed to fully open
constexpr float OPEN_STOP_GAP = 0.6f;      // fully open to the hard stop
constexpr float CLOSED_FREE = 1.0f;        // free travel below closed before the rack touches bottom
constexpr float SCREW_LEAD = 2.0f;
constexpr float SCREW_D2 = 7.0f;           // pitch diameter of the thread

}  // namespace params
}  // namespace cg
