// Arduino minimo para compilar el sketch en el PC (solo para la simulacion).
#pragma once
#include <cstdint>
#include <cstring>
#include <cstdlib>
#include <cmath>
#include <string>
#define PROGMEM
#define HIGH 1
#define LOW 0
#define INPUT 0
#define OUTPUT 1
#define INPUT_PULLUP 2
#define pgm_read_byte(a) (*(const uint8_t *)(a))
#define pgm_read_word(a) (*(const uint16_t *)(a))
#define pgm_read_dword(a) (*(const uint32_t *)(a))
#define pgm_read_pointer(a) (*(void *const *)(a))
#define F(x) (x)
#define radians(d) ((d) * 0.017453292519943295)
typedef bool boolean;
typedef uint8_t byte;
class __FlashStringHelper;
struct String : std::string {
  using std::string::string;
  void toCharArray(char *buf, size_t n) const { strncpy(buf, c_str(), n); }
};
template <class T> T min(T a, T b) { return a < b ? a : b; }
template <class T> T max(T a, T b) { return a > b ? a : b; }
enum { A0 = 100, A1, A2, A3, A4, A5, A6, A7 };
enum { D0 = 0, D1, D2, D3, D4, D5, D6, D7, D8, D9, D10, D11, D12, D13 };
unsigned long millis();
void delay(unsigned long ms);
void pinMode(int pin, int mode);
void digitalWrite(int pin, int v);
int digitalRead(int pin);
void tone(int pin, unsigned freq, unsigned long dur = 0);
void noTone(int pin);
uint32_t analogReadMilliVolts(int pin);
