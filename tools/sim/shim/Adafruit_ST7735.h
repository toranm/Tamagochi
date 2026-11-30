// Pantalla falsa: mismo interfaz que usa el sketch, dibuja en un framebuffer.
#pragma once
#include <Adafruit_GFX.h>
#define ST77XX_BLACK 0x0000
#define ST77XX_WHITE 0xFFFF
#define INITR_GREENTAB 0
#define INITR_REDTAB 1
#define INITR_BLACKTAB 2
extern uint16_t g_fb[160][128];
extern long g_oob;
class Adafruit_ST7735 : public Adafruit_GFX {
public:
  Adafruit_ST7735(int, int, int, int, int) : Adafruit_GFX(128, 160) {}
  void initR(int) {}
  void invertDisplay(bool) override {}
  void drawPixel(int16_t x, int16_t y, uint16_t c) override {
    if (x < 0 || y < 0 || x >= width() || y >= height()) { g_oob++; return; }
    g_fb[y][x] = c;
  }
};
