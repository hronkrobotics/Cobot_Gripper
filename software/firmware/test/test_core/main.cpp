// Runs the tests. Arguments: nothing, or a part of a test name, or --part i n to run every n-th test.
#include <cstdarg>
#include <cstdlib>
#include <cstring>
#include <chrono>

#include "test.h"

static int failures = 0;

std::vector<TestCase>& allTests() {
  static std::vector<TestCase> list;
  return list;
}

void failed(const char* file, int line, const std::string& what) {
  const char* name = strrchr(file, '/') != nullptr ? strrchr(file, '/') : strrchr(file, '\\');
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
  int part = 0, parts = 1, bad = 0;
  const char* filter = argc == 2 ? argv[1] : "";
  if (argc == 4 && strcmp(argv[1], "--part") == 0) {
    part = atoi(argv[2]);
    parts = atoi(argv[3]);
  }
  const auto& list = allTests();
  for (size_t i = 0; i < list.size(); i++) {
    if (static_cast<int>(i) % parts != part || strstr(list[i].name, filter) == nullptr) continue;
    failures = 0;
    const auto start = std::chrono::steady_clock::now();
    list[i].run();
    const std::chrono::duration<double> took = std::chrono::steady_clock::now() - start;
    printf("%s %s (%.2f s)\n", failures != 0 ? "FAIL" : "PASS", list[i].name, took.count());
    fflush(stdout);
    bad += failures != 0;
  }
  return bad != 0;
}
