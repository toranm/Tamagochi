// Simulador: ejecuta el sketch real con Adafruit_GFX y guarda capturas PPM.
#include <cstdio>
#include <vector>
#include <Adafruit_ST7735.h>
uint16_t g_fb[160][128];
long g_oob = 0;
static unsigned long g_now = 0;
static int g_pins[256];
static std::vector<unsigned> g_tones;
unsigned long millis() { return g_now; }
void delay(unsigned long ms) { g_now += ms; }
void pinMode(int p, int m) { if (m == INPUT_PULLUP) g_pins[p] = HIGH; }
void digitalWrite(int p, int v) { g_pins[p] = v; }
int digitalRead(int p) { return g_pins[p]; }
void tone(int, unsigned f, unsigned long) { g_tones.push_back(f); }
void noTone(int) {}
static uint32_t g_batt_mv = 0;                       // 0 = cable BAT sin conectar
uint32_t analogReadMilliVolts(int) { return g_batt_mv / 2; }

#include "../../firmware/VirtualPet/VirtualPet.ino"

static void shot(const char *name) {
  char path[256];
  snprintf(path, sizeof path, "out/%s.ppm", name);
  FILE *f = fopen(path, "wb");
  fprintf(f, "P6 128 160 255\n");
  for (auto &row : g_fb) for (uint16_t c : row) {
    uint8_t rgb[3] = { uint8_t((c >> 11) * 255 / 31), uint8_t(((c >> 5) & 63) * 255 / 63), uint8_t((c & 31) * 255 / 31) };
    fwrite(rgb, 1, 3, f);
  }
  fclose(f);
}
static void run(unsigned long ms) { unsigned long end = g_now + ms; while (g_now < end) { loop(); g_now += 5; } }
static void rawPress(int pin) { g_pins[pin] = LOW; run(60); g_pins[pin] = HIGH; run(60); }
// Como haria una persona: si la pantalla esta apagada, una pulsacion extra para despertarla.
static void press(int pin) { if (screenAsleep) rawPress(BACK_BUTTON_PIN); rawPress(pin); }
#define CHECK(c) do { if (!(c)) { printf("FALLO linea %d: %s\n", __LINE__, #c); fails++; } } while (0)

int main() {
  int fails = 0;
  setup();
  CHECK(currentScreen == TITLE); CHECK(g_pins[TFT_BACKLIGHT_PIN] == HIGH); CHECK(g_tones.size() == 5);
  shot("01_titulo");
  run(500); CHECK(currentScreen == TITLE);
  press(SELECT_BUTTON_PIN); CHECK(currentScreen == PET);
  shot("02_mascota");
  int x0 = petPositionX; run(59000);
  CHECK(!screenAsleep && g_pins[TFT_BACKLIGHT_PIN] == HIGH);
  run(1000);                                              // 1 minuto paseando sin tocar nada
  CHECK(screenAsleep && g_pins[TFT_BACKLIGHT_PIN] == LOW);
  CHECK(petPositionX != x0); CHECK(hunger == 66 && fun == 66 && happiness == 66);
  rawPress(SCROLL_BUTTON_PIN);                            // solo despierta, no abre el menu
  CHECK(!screenAsleep && g_pins[TFT_BACKLIGHT_PIN] == HIGH && currentScreen == PET);
  shot("03_mascota_paseo");
  press(SELECT_BUTTON_PIN); press(BACK_BUTTON_PIN); CHECK(currentScreen == PET);
  press(SCROLL_BUTTON_PIN); CHECK(currentScreen == MENU); shot("04_menu");
  run(60000); CHECK(hunger == 66);                        // fuera de la mascota no bajan
  press(SELECT_BUTTON_PIN); CHECK(currentScreen == STATUS_SCREEN); shot("05_estado");
  press(BACK_BUTTON_PIN); CHECK(currentScreen == MENU);
  press(SCROLL_BUTTON_PIN); CHECK(selectedMenuItem == 1); shot("06_menu_comida");
  press(SELECT_BUTTON_PIN); CHECK(currentScreen == FOOD); shot("07_comida_helado");
  press(SCROLL_BUTTON_PIN); CHECK(selectedFood == 1); shot("08_comida_hamburguesa");
  press(SCROLL_BUTTON_PIN); CHECK(selectedFood == 0); press(SCROLL_BUTTON_PIN);
  press(SELECT_BUTTON_PIN); CHECK(currentScreen == PET); CHECK(hunger == 91 && happiness == 71);
  press(SCROLL_BUTTON_PIN); press(SCROLL_BUTTON_PIN); press(SCROLL_BUTTON_PIN);
  CHECK(selectedMenuItem == 2);
  press(SCROLL_BUTTON_PIN); CHECK(selectedMenuItem == 0);  // da la vuelta
  press(SCROLL_BUTTON_PIN); press(SCROLL_BUTTON_PIN);
  press(SELECT_BUTTON_PIN); CHECK(currentScreen == PLAY); shot("09_jugar");
  press(BACK_BUTTON_PIN); CHECK(currentScreen == MENU);
  press(SELECT_BUTTON_PIN); press(SELECT_BUTTON_PIN); CHECK(currentScreen == PET);
  CHECK(fun == 81 && happiness == 86);
  for (int i = 0; i < 4; i++) {                            // limites 0..100
    press(SCROLL_BUTTON_PIN); press(SCROLL_BUTTON_PIN); press(SELECT_BUTTON_PIN); press(SELECT_BUTTON_PIN);
  }
  CHECK(hunger <= 100 && happiness == 100);
  press(SCROLL_BUTTON_PIN); press(SELECT_BUTTON_PIN); shot("10_estado_lleno");
  press(BACK_BUTTON_PIN); press(BACK_BUTTON_PIN); CHECK(currentScreen == PET);
  hunger = 2; run(60000); CHECK(hunger == 0);
  rawPress(BACK_BUTTON_PIN);                               // despertar
  g_pins[SCROLL_BUTTON_PIN] = LOW; run(3000);              // mantener pulsado = 1 sola pulsacion
  CHECK(currentScreen == MENU && selectedMenuItem == 0); g_pins[SCROLL_BUTTON_PIN] = HIGH; run(50);
  press(SELECT_BUTTON_PIN); shot("11_estado_hambre0");
  CHECK(readBatteryPercent() == -1);                       // sin bateria no hay icono
  g_batt_mv = 4200; CHECK(readBatteryPercent() == 100);
  g_batt_mv = 3750; CHECK(readBatteryPercent() == 50);
  g_batt_mv = 3000; CHECK(readBatteryPercent() == 0);
  g_batt_mv = 3900; press(BACK_BUTTON_PIN); press(SELECT_BUTTON_PIN); shot("12_estado_bateria");
  g_batt_mv = 3400; press(BACK_BUTTON_PIN); press(BACK_BUTTON_PIN); CHECK(currentScreen == PET);
  shot("13_mascota_bateria_baja");
  CHECK(g_oob == 0);
  if (fails) printf("%d FALLOS\n", fails); else printf("SIMULACION OK\n");
  return fails != 0;
}
