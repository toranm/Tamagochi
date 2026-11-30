#pragma once
#include "Arduino.h"
class Print {
public:
  virtual ~Print() {}
  virtual size_t write(uint8_t) = 0;
  size_t print(const char *s) { size_t n = 0; while (*s) n += write((uint8_t)*s++); return n; }
  size_t print(int v) { return print(std::to_string(v).c_str()); }
};
