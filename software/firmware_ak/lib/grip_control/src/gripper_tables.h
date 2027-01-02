// Written by tools/make_grippers.py from the motion files of the CAD. Do not edit. Calculated, nothing was measured.
#pragma once
#include "controller.h"

namespace grip {

// ---- mechanical/rail/motion.json: -3.8 to 335.7 deg from stop to stop, at most 24.0 mm/rad, springs 21.7 N closed and 55.2 N open, does not park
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
    "rail", Gearing(RAIL_ROWS, 2, 0.950f, 2), RAIL_LIMITS, 4, RAIL_HOLDS, 8,
    -0.06667f, 5.85837f,                        // rad, the rubber stops
    0.00000f, 0.00000f, 0.00000f,               // rad, parking place: from, middle, to. All 0 = does not park
    100.0f,                                     // N that it may grip with
    5.0f, 5.6250f, 3.142f, 1.047f,              // mm and rad: from here on slowly to the stops. rad/s there, rad/s of homing
    0.001573f, 0.213f, 0.136f,                  // kg m2, kg of one finger, N m of friction
    0.300f,                                     // N m that homing may push against a stop
    1.050f, 0.840f, 567.0f,                     // N m for ever, N m that it is warm from at power on, s
    1.0f,                                       // 1 = opens while the face of the motor turns clockwise, as you look at it. -1 = counterclockwise
    0.00f, 1000.00f, 100.0f,                    // mm where the pads meet, rad/s that no move goes above, mm where the empty hand waits after homing
    20.0f, 0.30f};                              // N/mm of a finger with its pad, N per mm/s of the contact peak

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
    {0.0f, 60.0f},
    {20.0f, 57.1f},
    {40.0f, 54.2f},
    {60.0f, 51.4f},
    {70.0f, 50.0f},
    {80.0f, 48.3f},
    {100.0f, 45.0f},
    {120.0f, 39.1f},
    {134.0f, 35.0f},
    {140.0f, 35.0f}};
constexpr Gripper LINK{
    "link", Gearing(LINK_ROWS, 10, 0.930f, 2), LINK_LIMITS, 15, LINK_HOLDS, 10,
    -0.09250f, 4.67050f,                        // rad, the rubber stops
    4.56927f, 4.62163f, 4.65654f,               // rad, parking place: from, middle, to. All 0 = does not park
    100.0f,                                     // N that it may grip with
    5.0f, 4.5832f, 3.142f, 1.047f,              // mm and rad: from here on slowly to the stops. rad/s there, rad/s of homing
    0.001644f, 0.120f, 0.100f,                  // kg m2, kg of one finger, N m of friction
    0.280f,                                     // N m that homing may push against a stop
    1.250f, 1.000f, 2258.0f,                    // N m for ever, N m that it is warm from at power on, s
    -1.0f,                                      // 1 = opens while the face of the motor turns clockwise, as you look at it. -1 = counterclockwise
    0.00f, 1000.00f, 100.0f,                    // mm where the pads meet, rad/s that no move goes above, mm where the empty hand waits after homing
    20.0f, 0.30f};                              // N/mm of a finger with its pad, N per mm/s of the contact peak

// ---- mechanical/iris/motion.json: -5.8 to 292.0 deg from stop to stop, at most 38.4 mm/rad, springs 6.8 N closed and 47.1 N open, does not park
// Largest error of the table: 0.0011 mm and 0.018 mm/rad.
constexpr Row IRIS_ROWS[] = {                  // rad, mm, mm/rad, N
    {-0.078959f, -0.4000f, 38.4070f, 6.76f},
    {1.017108f, 40.8550f, 36.5250f, 9.56f},
    {1.839141f, 69.8290f, 33.7870f, 12.32f},
    {2.478525f, 90.5500f, 30.9290f, 15.15f},
    {2.935207f, 104.1380f, 28.5290f, 17.73f},
    {3.300557f, 114.1800f, 26.4120f, 20.28f},
    {3.665907f, 123.4180f, 24.1320f, 23.43f},
    {3.939924f, 129.7850f, 22.3250f, 26.33f},
    {4.213940f, 135.6460f, 20.4410f, 29.85f},
    {4.396624f, 139.2620f, 19.1450f, 32.65f},
    {4.579290f, 142.6390f, 17.8200f, 35.92f},
    {4.761974f, 145.7710f, 16.4680f, 39.77f},
    {4.853307f, 147.2440f, 15.7820f, 41.97f},
    {4.944657f, 148.6540f, 15.0900f, 44.39f},
    {5.035990f, 150.0000f, 14.3920f, 47.06f}};
constexpr Limit IRIS_LIMITS[] = {              // mm, N m closing, N m opening
    {4.0f, 1.050f, 1.500f},
    {20.0f, 1.000f, 1.500f},
    {120.0f, 0.750f, 1.500f},
    {135.0f, 0.450f, 1.500f},
    {150.0f, 0.300f, 1.500f}};
constexpr Hold IRIS_HOLDS[] = {                // mm, N on one finger for hours
    {4.0f, 24.0f},
    {20.0f, 24.4f},
    {40.0f, 25.5f},
    {60.0f, 27.2f},
    {80.0f, 29.7f},
    {100.0f, 33.7f},
    {120.0f, 40.6f},
    {135.0f, 42.5f},
    {150.0f, 46.0f}};
constexpr Gripper IRIS{
    "iris", Gearing(IRIS_ROWS, 15, 0.950f, 3), IRIS_LIMITS, 5, IRIS_HOLDS, 9,
    -0.10175f, 5.09706f,                        // rad, the rubber stops
    0.00000f, 0.00000f, 0.00000f,               // rad, parking place: from, middle, to. All 0 = does not park
    55.0f,                                      // N that it may grip with
    8.6f, 4.6569f, 3.142f, 1.047f,              // mm and rad: from here on slowly to the stops. rad/s there, rad/s of homing
    0.001656f, 0.000f, 0.119f,                  // kg m2, kg of one finger, N m of friction
    0.300f,                                     // N m that homing may push against a stop
    1.100f, 0.880f, 1200.0f,                    // N m for ever, N m that it is warm from at power on, s
    1.0f,                                       // 1 = opens while the face of the motor turns clockwise, as you look at it. -1 = counterclockwise
    2.63f, 5.03f, 12.0f,                        // mm where the pads meet, rad/s that no move goes above, mm where the empty hand waits after homing
    50.0f, 0.40f};                              // N/mm of a finger with its pad, N per mm/s of the contact peak

}  // namespace grip
