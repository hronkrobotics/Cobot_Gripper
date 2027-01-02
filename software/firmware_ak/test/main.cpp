// Runs the tests of all three libraries. Argument: nothing, or a part of a test name.
#include <chrono>
#include <cstdarg>
#include <cstring>

#include "check.h"
#include "plant.h"

static int failures = 0;

std::vector<TestCase>& allTests() {
  static std::vector<TestCase> list;
  return list;
}
void failed(const char* file, int line, const std::string& what) {
  const char* name = std::strrchr(file, '/') != nullptr ? std::strrchr(file, '/') : std::strrchr(file, '\\');
  if (++failures <= 8) printf("     %s:%d  %s\n", name != nullptr ? name + 1 : file, line, what.c_str());
}
void note(const char* format, ...) {
  va_list args;
  va_start(args, format);
  printf("     ");
  vprintf(format, args);
  printf("\n");
  va_end(args);
}

int main(int argc, char** argv) {
  const char* filter = argc > 1 ? argv[1] : "";
  int bad = 0, count = 0;
  for (const TestCase& t : allTests()) {
    if (std::strstr(t.name, filter) == nullptr) continue;
    failures = sim::Machine::impossible = 0;
    const auto start = std::chrono::steady_clock::now();
    t.run();
    if (sim::Machine::impossible > 0) { note("%d times a part or a wall came where the fingers were already. See put()", sim::Machine::impossible); failures++; }
    const double took = std::chrono::duration<double>(std::chrono::steady_clock::now() - start).count();
    printf("%s %s, %.1f s\n", failures != 0 ? "FAIL" : "PASS", t.name, took);
    fflush(stdout);
    bad += failures != 0;
    count++;
  }
  printf("\n%d passed, %d failed\n", count - bad, bad);
  return bad != 0 || count == 0;
}
