// Modbus frames, byte for byte, and everything that can go wrong on the line.
#include <random>

#include "rig.h"

using namespace cg;

// Registers with fixed content, to check frames without the gripper behind them.
class Fixed : public RegisterBank {
 public:
  std::map<uint16_t, uint16_t> regs;
  int writes = 0;
  bool readRegisters(uint16_t first, uint16_t count, uint16_t* out) override {
    for (int i = 0; i < count; i++) {
      const auto it = regs.find(static_cast<uint16_t>(first + i));
      if (it == regs.end()) return false;
      out[i] = it->second;
    }
    return true;
  }
  bool writeRegisters(uint16_t first, uint16_t count, const uint16_t* in) override {
    if (regs.find(first) == regs.end()) return false;
    for (int i = 0; i < count; i++) regs[static_cast<uint16_t>(first + i)] = in[i];
    writes++;
    return true;
  }
};

static std::string exchange(RegisterBank& bank, const char* request) {
  RtuPort port(bank);
  for (uint8_t b : hex(request)) port.receive(b, 1000);
  uint8_t reply[RTU_MAX];
  const size_t n = port.poll(1000 + 1750, reply);
  return text(Bytes(reply, reply + n));
}

TEST(crc_check_value) {
  const uint8_t digits[] = "123456789";
  CHECK_EQ(crc16(digits, 9), 0x4B37);
}

// Requests and replies published for common two-finger grippers with Modbus RTU.
TEST(published_frames) {
  Fixed b;
  const auto status = [&b](uint16_t r0, uint16_t r1, uint16_t r2) {
    b.regs[2000] = r0;
    b.regs[2001] = r1;
    b.regs[2002] = r2;
  };
  for (uint16_t a = 1000; a < 1008; a++) b.regs[a] = 0x1111;
  CHECK_EQ(exchange(b, "09 10 03 E8 00 03 06 00 00 00 00 00 00 73 30"), "09 10 03 E8 00 03 01 30");   // clear rACT
  CHECK_EQ(b.regs[1000] | b.regs[1001] | b.regs[1002], 0);
  CHECK_EQ(exchange(b, "09 10 03 E8 00 03 06 01 00 00 00 00 00 72 E1"), "09 10 03 E8 00 03 01 30");   // set rACT
  CHECK_EQ(b.regs[1000], 0x0100);
  CHECK_EQ(b.regs[1003], 0x1111);
  status(0x1100, 0, 0);
  CHECK_EQ(exchange(b, "09 04 07 D0 00 01 30 0F"), "09 04 02 11 00 54 A1");                           // activating
  status(0x3100, 0, 0);
  CHECK_EQ(exchange(b, "09 04 07 D0 00 01 30 0F"), "09 04 02 31 00 4D 61");                           // activated
  CHECK_EQ(exchange(b, "09 10 03 E8 00 03 06 09 00 00 FF FF FF 42 29"), "09 10 03 E8 00 03 01 30");   // close
  CHECK_EQ(b.regs[1000], 0x0900);
  CHECK_EQ(b.regs[1001], 0x00FF);
  CHECK_EQ(b.regs[1002], 0xFFFF);
  CHECK_EQ(exchange(b, "09 10 03 E8 00 03 06 09 00 00 00 FF FF 72 19"), "09 10 03 E8 00 03 01 30");   // open
  status(0x3900, 0x00FF, 0x0E0A);
  CHECK_EQ(exchange(b, "09 04 07 D0 00 03 B1 CE"), "09 04 06 39 00 00 FF 0E 0A B6 6D");               // moving
  status(0xB900, 0x00FF, 0xBD00);
  CHECK_EQ(exchange(b, "09 04 07 D0 00 03 B1 CE"), "09 04 06 B9 00 00 FF BD 00 5C 9A");               // gripped
  CHECK_EQ(exchange(b, "09 03 07 D0 00 03 04 0E"), "09 03 06 B9 00 00 FF BD 00 1D 7C");               // the same with FC 03
  status(0xF900, 0x0000, 0x0D00);
  CHECK_EQ(exchange(b, "09 04 07 D0 00 03 B1 CE"), "09 04 06 F9 00 00 00 0D 00 17 AA");               // opened
  status(0x3900, 0x0000, 0xBB10);
  CHECK_EQ(exchange(b, "09 04 07 D0 00 03 B1 CE"), "09 04 06 39 00 00 00 BB 10 71 06");
  CHECK_EQ(exchange(b, "09 10 03 E9 00 02 04 60 E6 3C C8 EC 7C"), "09 10 03 E9 00 02 91 30");         // position, speed, force
  CHECK_EQ(b.regs[1001], 0x60E6);
  CHECK_EQ(b.regs[1002], 0x3CC8);
  status(0xE000, 0x0000, 0x0000);
  CHECK_EQ(exchange(b, "09 04 07 D0 00 02 70 0E"), "09 04 04 E0 00 00 00 45 84");
  status(0x0100, 0x09E6, 0);
  CHECK_EQ(exchange(b, "09 17 07 D0 00 02 03 E9 00 02 04 00 E6 3C C8 2D 0C"), "09 17 04 01 00 09 E6 F6 C1");
  status(0x3900, 0x00FF, 0x0E0A);
  CHECK_EQ(exchange(b, "09 17 07 D0 00 03 03 E8 00 03 06 09 00 00 FF FF FF E6 3E"), "09 17 06 39 00 00 FF 0E 0A F7 74");
  CHECK_EQ(exchange(b, "09 10 03 E8 00 03 06 31 00 00 00 00 00 77 11"), "09 10 03 E8 00 03 01 30");   // automatic release
  CHECK_EQ(b.regs[1000], 0x3100);
}

// The same requests against the gripper itself.
TEST(frames_on_the_gripper) {
  Rig r;
  r.ms(50);
  CHECK_EQ(r.ask("09 04 07 D0 00 01 30 0F"), text(withCrc(hex("09 04 02 00 00"))));
  CHECK_EQ(r.ask("09 10 03 E8 00 03 06 00 00 00 00 00 00 73 30"), "09 10 03 E8 00 03 01 30");
  CHECK_EQ(r.ask("09 10 03 E8 00 03 06 01 00 00 00 00 00 72 E1"), "09 10 03 E8 00 03 01 30");
  CHECK_EQ(r.ask("09 04 07 D0 00 01 30 0F"), "09 04 02 11 00 54 A1");      // activating, already in the next request
  CHECK(r.finish() > 0);
  CHECK_EQ(r.ask("09 04 07 D0 00 01 30 0F"), "09 04 02 31 00 4D 61");
  CHECK_EQ(r.ask("09 10 03 E8 00 03 06 09 00 00 00 FF FF 72 19"), "09 10 03 E8 00 03 01 30");
  CHECK_EQ(r.status().contact, 0);
  r.finish();
  Status s = r.status();
  CHECK_EQ(s.contact, 3);
  CHECK_EQ(s.position, 3);
  r.sim.c.objectWidth = 40;
  // one message writes the command and reads the answer to it
  const Bytes reply = r.ask(hex("09 17 07 D0 00 03 03 E8 00 03 06 09 00 00 FF FF FF E6 3E"));
  CHECK_EQ(reply.size(), size_t{11});
  CHECK_EQ(text(Bytes(reply.begin(), reply.begin() + 8)), "09 17 06 39 00 00 FF 03");
  r.finish();
  s = r.status();
  CHECK_EQ(s.contact, 2);
  CHECK_EQ(s.echo, 255);
  CHECK_NEAR(s.position, 230 - 40 / 0.6167, 1.5);
  const Bytes six = r.ask(hex("09 03 07 D0 00 06 C4 0D"));                 // six registers, the spare ones are 0
  CHECK_EQ(six.size(), size_t{17});
  CHECK_EQ(text(Bytes(six.begin() + 9, six.begin() + 15)), "00 00 00 00 00 00");
  CHECK_EQ(r.ask(withCrc(hex("09 04 07 D0 00 08"))).size(), size_t{21});
  CHECK_EQ(r.ask(withCrc(hex("09 03 03 E8 00 03"))).size(), size_t{11});   // the command block can be read too
}

TEST(partial_writes_keep_the_rest) {
  Rig r;
  r.ms(20);
  CHECK(r.activate());
  r.go(0, 200, 100);
  CHECK_EQ(text(r.ask(withCrc(hex("09 06 03 E9 00 50")))), text(withCrc(hex("09 06 03 E9 00 50"))));  // position alone
  Command c = r.g().lastCommand();
  CHECK_EQ(c.action, 9);
  CHECK_EQ(c.position, 0x50);
  CHECK_EQ(c.speed, 200);
  CHECK_EQ(c.force, 100);
  r.ask("09 10 03 E9 00 02 04 60 E6 3C C8 EC 7C");                         // the 60 is in a reserved byte
  c = r.g().lastCommand();
  CHECK_EQ(c.action, 9);
  CHECK_EQ(c.position, 0xE6);
  CHECK_EQ(c.speed, 0x3C);
  CHECK_EQ(c.force, 0xC8);
  r.ask(withCrc(hex("09 10 03 EA 00 01 02 11 22")));                       // speed and force alone
  c = r.g().lastCommand();
  CHECK_EQ(c.position, 0xE6);
  CHECK_EQ(c.speed, 0x11);
  CHECK_EQ(c.force, 0x22);
  r.ask(withCrc(hex("09 10 03 E8 00 01 02 01 00")));                       // action alone: stop
  c = r.g().lastCommand();
  CHECK_EQ(c.action, 1);
  CHECK_EQ(c.position, 0xE6);
  CHECK_EQ(r.status().going, false);
}

TEST(silent_on_errors) {
  Rig r;
  r.ms(5);
  const auto quiet = [&r](Bytes request) { return r.ask(request).empty(); };
  CHECK(quiet(hex("09 04 07 D0 00 01 30 0E")));               // bad CRC
  CHECK(quiet(withCrc(hex("08 04 07 D0 00 01"))));            // another slave
  CHECK(quiet(withCrc(hex("00 10 03 E8 00 03 06 01 00 00 00 00 00"))));   // broadcast must never activate
  CHECK(r.g().state() == State::RESET);
  CHECK(quiet(withCrc(hex("09 01 07 D0 00 01"))));            // function code we do not have
  CHECK(quiet(withCrc(hex("09 05 07 D0 FF 00"))));
  CHECK(quiet(withCrc(hex("09 03 07 D0 00 00"))));            // no registers
  CHECK(quiet(withCrc(hex("09 03 07 D0 00 7E"))));            // too many
  CHECK(quiet(withCrc(hex("09 03 07 D0 00 09"))));            // runs over the end of the block
  CHECK(quiet(withCrc(hex("09 03 12 34 00 01"))));            // unknown address
  CHECK(quiet(withCrc(hex("09 03 FF FF 00 02"))));
  CHECK(quiet(withCrc(hex("09 06 07 D0 00 01"))));            // status cannot be written
  CHECK(quiet(withCrc(hex("09 10 03 E8 00 03 04 01 00 00 00"))));   // byte count does not fit
  CHECK(!quiet(hex("09 04 07 D0 00 01 30 0F")));              // and still alive
}

TEST(finds_requests_in_a_byte_stream) {
  Fixed b;
  b.regs[2000] = 0x3100;
  RtuPort port(b);
  uint8_t reply[RTU_MAX];
  uint32_t t = 0;
  const auto feed = [&](const Bytes& data) {
    for (uint8_t c : data) port.receive(c, t += 87);
  };
  const Bytes request = hex("09 04 07 D0 00 01 30 0F");
  const std::string good = "09 04 02 31 00 4D 61";
  const auto answered = [&](uint32_t wait) {
    const size_t n = port.poll(t + wait, reply);
    return text(Bytes(reply, reply + n));
  };
  feed(hex("00 FF 09 09 55"));                                // noise, even with our id in it
  feed(request);
  CHECK_EQ(answered(1750), good);
  feed(hex("0B 04 07 D0 00 01 31 ED"));                       // another slave is asked and answers
  feed(hex("0B 04 02 09 04 A6 A2"));
  feed(request);
  CHECK_EQ(answered(1750), good);
  feed(Bytes(request.begin(), request.begin() + 5));          // cut off, then a long pause
  CHECK_EQ(answered(1750), "");
  t += 20000;
  CHECK_EQ(answered(0), "");
  feed(request);
  CHECK_EQ(answered(1750), good);
  CHECK_EQ(port.errors(), 2u);                                // the cut one, and 09 04 in the talk of the other slave
  feed(Bytes(request.begin(), request.begin() + 3));          // in pieces, the master is slow
  CHECK_EQ(answered(900), "");
  t += 900;
  feed(Bytes(request.begin() + 3, request.end()));
  CHECK_EQ(answered(1750), good);
  CHECK_EQ(port.frames(), 4u);
}

TEST(waits_before_the_reply) {
  Fixed b;
  b.regs[2000] = 0;
  uint8_t reply[RTU_MAX];
  for (uint32_t baud : {9600u, 19200u, 115200u}) {
    RtuPort port(b);
    port.setBaud(baud);
    for (uint8_t c : hex("09 04 07 D0 00 01 30 0F")) port.receive(c, 5000);
    const uint32_t gap = baud == 9600 ? 4010 : (baud == 19200 ? 2005 : 1750);      // 3.5 characters, at least 1.75 ms
    CHECK_EQ(port.poll(5000 + gap - 20, reply), size_t{0});
    CHECK_EQ(port.poll(5000 + gap, reply), size_t{7});
    CHECK_EQ(port.poll(5000 + gap + 10, reply), size_t{0});                        // only once
  }
}

// Random bytes must never crash, answer without a good CRC, or move the gripper.
TEST(random_bytes) {
  std::mt19937 rng(5);
  Rig r;
  r.ms(5);
  uint8_t reply[RTU_MAX];
  size_t answers = 0;
  uint32_t t = 0;
  const Bytes base = hex("09 10 03 E8 00 03 06 01 00 00 00 00 00 72 E1");
  for (int i = 0; i < 200000; i++) {
    Bytes data;
    if (i % 2) {
      data = base;                                            // a good request with one wrong bit
      data[rng() % data.size()] ^= static_cast<uint8_t>(1 << rng() % 8);
    } else {
      for (size_t n = rng() % 40; n > 0; n--) data.push_back(static_cast<uint8_t>(rng() % 4 ? rng() : 9));
    }
    for (uint8_t c : data) r.fw->bus.receive(c, t);
    t += 10000;
    answers += r.fw->bus.poll(t, reply) > 0;
  }
  CHECK(r.g().state() == State::RESET);
  CHECK(answers <= 5);                                        // 1 in 65536 random strings has a good CRC
  note("%d of 200000 random messages were answered", static_cast<int>(answers));
}

TEST(own_registers) {
  Rig r;
  r.fw->registers.setSerial(0x1234ABCD);
  r.ms(50);
  const Bytes name = r.ask(withCrc(hex("09 03 01 F4 00 03")));
  CHECK_EQ(std::string(name.begin() + 3, name.begin() + 9), "CG1.00");     // our own name, not that of another product
  const Bytes serial = r.ask(withCrc(hex("09 03 01 FE 00 04")));
  CHECK_EQ(std::string(serial.begin() + 3, serial.begin() + 11), "1234ABCD");
  CHECK(r.activate());
  r.moveTo(100);
  // the host tool reads 3000 to 3003: opening, lead, supply, encoder
  const Bytes d = r.ask(withCrc(hex("09 03 0B B8 00 04")));
  CHECK_EQ(d.size(), size_t{13});
  CHECK_NEAR((d[3] << 8 | d[4]) * 0.01, r.sim.opening(), 0.2);
  CHECK_NEAR(static_cast<int16_t>(d[5] << 8 | d[6]) * 0.01, 0.0, 0.3);
  CHECK_EQ(d[7] << 8 | d[8], 2400);
  CHECK((d[9] << 8 | d[10]) < 4096);
  CHECK_EQ(r.reg(3004), 2);                                   // ready
  CHECK_EQ(r.reg(3014), 32);                                  // microsteps
  CHECK_EQ(r.reg(3000 + D_COUNT - 1) >= 0, true);
  CHECK_EQ(r.reg(3000 + D_COUNT), -1);
}

TEST(settings_registers) {
  Rig r;
  r.ms(5);
  CHECK_EQ(r.reg(4000), 9);
  CHECK_EQ(r.reg(4001), 1152);
  const int hold = 4000 + S_HOLD;
  CHECK_EQ(r.ask(withCrc({9, 6, 0x0F, static_cast<uint8_t>(hold - 0x0F00), 0x01, 0x2C})).size(), size_t{8});
  CHECK_EQ(r.reg(hold), 300);
  // one value out of range: nothing changes, no answer
  CHECK(r.ask(withCrc({9, 16, 0x0F, 0xA0, 0, 2, 4, 0, 5, 0, 1})).empty());
  CHECK_EQ(r.reg(4000), 9);
  CHECK_EQ(r.memory.writes, 0);                               // nothing is written before save
  CHECK(!r.ask(withCrc({9, 6, 0x10, 0x04, 0, 1})).empty());   // 4100 = 1: save
  r.ms(3);
  CHECK_EQ(r.memory.writes, 1);
  r.boot();
  r.ms(3);
  CHECK_EQ(r.reg(hold), 300);
  CHECK(!r.ask(withCrc({9, 6, 0x10, 0x04, 0, 2})).empty());   // 2: standard settings
  CHECK_EQ(r.reg(hold), 400);
  CHECK(!r.fw->registers.restartNow());
  CHECK(!r.ask(withCrc({9, 6, 0x10, 0x04, 0, 3})).empty());   // 3: restart
  CHECK(r.fw->registers.restartNow());
}
