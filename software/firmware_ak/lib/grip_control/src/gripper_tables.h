// Written by tools/make_grippers.py from the motion files of the CAD. Do not edit. Calculated, nothing was measured.
#pragma once
#include "controller.h"

namespace grip {

// ---- mechanical/rail/motion.json: -1.7 to 335.7 deg from stop to stop, at most 24.0 mm/rad, springs 21.7 N closed and 55.2 N open, does not park
// Largest error of the table: 0.0008 mm and 0.016 mm/rad.
constexpr Row RAIL_ROWS[] = {                  // rad, mm, mm/rad, N
    {-0.020839f, -0.5000f, 24.0000f, 21.69f},
    {5.833327f, 140.0000f, 24.0000f, 55.21f}};
constexpr Limit RAIL_LIMITS[] = {              // mm, N m closing, N m opening
    {0.0f, 2.070f, 2.430f},
    {120.0f, 1.350f, 2.430f},
    {135.0f, 1.260f, 2.400f},
    {140.0f, 1.230f, 2.400f}};
constexpr Hold RAIL_HOLDS[] = {                // mm, N on one finger for hours
    {0.0f, 61.8f},
    {20.0f, 66.6f},
    {40.0f, 71.4f},
    {60.0f, 76.1f},
    {80.0f, 80.0f},
    {100.0f, 80.0f},
    {120.0f, 80.0f},
    {140.0f, 80.0f}};
constexpr Gripper RAIL{
    "rail", Gearing(RAIL_ROWS, 2, 0.950f), RAIL_LIMITS, 4, RAIL_HOLDS, 8,
    -0.02915f, 5.85837f,                        // rad, the rubber stops
    0.00000f, 0.00000f, 0.00000f,               // rad, parking place: from, middle, to. All 0 = does not park
    100.0f,                                     // N that it may grip with
    5.0f, 5.6250f, 3.142f, 1.047f,              // mm and rad: from here on slowly to the stops. rad/s there, rad/s of homing
    0.001573f, 0.213f, 0.136f,                  // kg m2, kg of one finger, N m of friction
    0.300f,                                     // N m that homing may push against a stop
    1.050f, 0.840f, 567.0f,                     // N m for ever, N m that it is warm from at power on, s
    1.0f};                                      // 1 = a positive angle opens

// ---- mechanical/link/motion.json: -5.3 to 267.6 deg from stop to stop, at most 36.7 mm/rad, springs 28.4 N closed and 49.2 N open, parks at 264.8 deg
// Largest error of the table: 0.0094 mm and 0.120 mm/rad.
constexpr Row LINK_ROWS[] = {                  // rad, mm, mm/rad, N
    {-0.085172f, -2.5000f, 29.2860f, 28.37f},
    {0.899543f, 27.4256f, 31.6420f, 31.92f},
    {1.705012f, 53.9475f, 34.3330f, 35.49f},
    {2.331585f, 76.1800f, 36.4720f, 38.79f},
    {2.958159f, 99.0193f, 35.7970f, 42.48f},
    {3.853338f, 129.4452f, 32.1620f, 47.59f},
    {4.121770f, 136.9577f, 20.6050f, 48.76f},
    {4.300840f, 139.4330f, 7.3690f, 49.12f},
    {4.479911f, 139.9904f, 0.3115f, 49.20f},
    {4.569272f, 140.0000f, 0.0000f, 49.21f}};
constexpr Limit LINK_LIMITS[] = {              // mm, N m closing, N m opening
    {0.0f, 1.900f, 2.430f},
    {5.0f, 1.900f, 2.430f},
    {20.0f, 2.060f, 2.430f},
    {40.0f, 2.210f, 2.430f},
    {60.0f, 2.420f, 2.430f},
    {80.0f, 2.430f, 2.430f},
    {90.0f, 2.430f, 2.430f},
    {100.0f, 2.370f, 2.430f},
    {110.0f, 2.160f, 2.430f},
    {120.0f, 1.880f, 2.430f},
    {125.0f, 1.720f, 2.430f},
    {130.0f, 1.520f, 2.430f},
    {134.0f, 1.270f, 2.430f},
    {138.0f, 0.810f, 1.670f},
    {140.0f, 0.300f, 0.300f}};
constexpr Hold LINK_HOLDS[] = {                // mm, N on one finger for hours
    {0.0f, 68.1f},
    {20.0f, 68.5f},
    {40.0f, 68.9f},
    {60.0f, 69.5f},
    {80.0f, 70.0f},
    {105.0f, 70.0f},
    {110.0f, 65.0f},
    {134.0f, 65.0f},
    {136.0f, 48.6f},
    {140.0f, 49.2f}};
constexpr Gripper LINK{
    "link", Gearing(LINK_ROWS, 10, 0.930f), LINK_LIMITS, 15, LINK_HOLDS, 10,
    -0.09250f, 4.67050f,                        // rad, the rubber stops
    4.56927f, 4.62163f, 4.65654f,               // rad, parking place: from, middle, to. All 0 = does not park
    100.0f,                                     // N that it may grip with
    5.0f, 4.5832f, 3.142f, 1.047f,              // mm and rad: from here on slowly to the stops. rad/s there, rad/s of homing
    0.001644f, 0.120f, 0.100f,                  // kg m2, kg of one finger, N m of friction
    0.280f,                                     // N m that homing may push against a stop
    1.250f, 1.000f, 2258.0f,                    // N m for ever, N m that it is warm from at power on, s
    1.0f};                                      // 1 = a positive angle opens

}  // namespace grip
