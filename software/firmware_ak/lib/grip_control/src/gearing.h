// From motor angle to finger opening, and from motor torque to pad force, for any gripper: one small table.
//
//   angle    rad at the motor output, 0 = hard pads touch, larger = more open
//   opening  mm between the pads. The table begins a little below 0: soft pads give way
//   slope    mm of opening per rad. The same number gives the force, because power in = power out:
//            pad force on EACH finger [N] = torque [N m] x 1000 / slope x efficiency / pairs
//   pairs    number of fingers / 2. The opening is twice the way of one finger, so two fingers take force x slope / 1000 from the motor,
//            three fingers 3/2 of it
//            It may end at 0: there the cam is flat, the fingers stand still while the motor turns on to its parking place
//   spring   N on EACH finger from the closing springs, a straight line between two rows
//
// tools/make_grippers.py writes the rows from the motion files of the CAD. Between two rows the curve is a cubic that keeps both slopes.
#pragma once

namespace grip {

struct Row {
  float angle, opening, slope, spring;
};

class Gearing {
 public:
  constexpr Gearing(const Row* rows, int count, float efficiency, int fingers) : rows_(rows), count_(count), efficiency_(efficiency), pairs_(static_cast<float>(fingers) * 0.5f) {}
  struct Point {
    float opening, slope, spring;
  };
  Point at(float angle) const;                  // past both ends: a straight line with the last slope, the same spring
  float opening(float angle) const { return at(angle).opening; }
  float slope(float angle) const { return at(angle).slope; }
  float spring(float angle) const { return at(angle).spring; }
  float pull(int row) const { return rows_[row].spring * rows_[row].slope * 0.001f * pairs_; }                  // N m that the springs give there, without losses
  float angle(float opening) const;             // past a flat end: the end
  float force(float torque, float angle) const { return torque * 1000.0f / slope(angle) * efficiency_ / pairs_; }          // not on a flat end
  float torque(float force, float angle) const { return force * slope(angle) / 1000.0f / efficiency_ * pairs_; }
  float efficiency() const { return efficiency_; }
  float pairs() const { return pairs_; }
  float steepest() const;                       // mm/rad
  float strongestPull() const;                  // N m
  int count() const { return count_; }
  const Row& row(int i) const { return rows_[i]; }
  float maxAngle() const { return rows_[count_ - 1].angle; }
  float maxOpening() const { return rows_[count_ - 1].opening; }
  bool good() const;                            // rising, smooth enough, and inside one turn of the motor so that the angle is known after power on

 private:
  const Row* rows_;
  int count_;
  float efficiency_, pairs_;
};

}  // namespace grip
