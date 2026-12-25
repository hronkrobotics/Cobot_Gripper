// Small test helpers, no test framework needed. Same style as software/firmware/test.
#pragma once
#include <cmath>
#include <cstdio>
#include <string>
#include <type_traits>
#include <vector>

struct TestCase {
  const char* name;
  void (*run)();
};
std::vector<TestCase>& allTests();
void failed(const char* file, int line, const std::string& what);
void note(const char* format, ...);      // a number worth seeing in the report

struct AddTest {
  AddTest(const char* name, void (*run)()) { allTests().push_back({name, run}); }
};
#define TEST(name)                              \
  static void name();                           \
  static const AddTest add_##name(#name, name); \
  static void name()

#define CHECK(...)                                                   \
  do {                                                               \
    if (!(__VA_ARGS__)) failed(__FILE__, __LINE__, #__VA_ARGS__);    \
  } while (0)

inline std::string shown(const std::string& v) { return "\"" + v + "\""; }
template <class T, class = std::enable_if_t<std::is_arithmetic_v<T>>>
std::string shown(T v) { return std::to_string(v); }

template <class A, class B>
void checkEqual(const A& a, const B& b, const char* what, const char* file, int line) {
  if (!(a == b)) failed(file, line, std::string(what) + ": " + shown(a) + " is not " + shown(b));
}
#define CHECK_EQ(a, b) checkEqual(a, b, #a, __FILE__, __LINE__)

inline void checkNear(double a, double b, double by, const char* text, const char* file, int line) {
  if (!(std::fabs(a - b) <= by))
    failed(file, line, std::string(text) + ": " + std::to_string(a) + " is not " + std::to_string(b) + " +/- " + std::to_string(by));
}
#define CHECK_NEAR(a, b, by) checkNear(static_cast<double>(a), static_cast<double>(b), static_cast<double>(by), #a, __FILE__, __LINE__)
