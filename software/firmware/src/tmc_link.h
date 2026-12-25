// One wire link to a TMC2209 driver. Only used with the setting tmc = 1.
#pragma once

namespace tmc_link {

void begin();                       // the pin rests high, that is also right for drivers without a UART
bool setUp(float peakAmps);         // sets current and mode. Takes up to 25 ms, only call it with the motor off

}  // namespace tmc_link
