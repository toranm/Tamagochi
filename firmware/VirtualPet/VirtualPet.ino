// =====================================================================
//  Mi Mascota Virtual  -  Tamagotchi con Arduino Nano ESP32 + ST7735
//
//  Basado en el tutorial "How To Build Your Own Virtual Pet" (Coco).
//  Librerias necesarias (Gestor de librerias del IDE de Arduino):
//    - Adafruit GFX Library
//    - Adafruit ST7735 and ST7789 Library
//
//  Cableado (igual que en el video y que la PCB de /pcb):
//    Pantalla  VCC->3V3  GND->GND  DIN->A1  CLK->A2  CS->A3
//              DC->A4    RST->A5   BL->A6
//    Botones   SCROLL->D3   SELECT->D4   BACK->D5   (el otro pin a GND)
//    Zumbador  (+)->D8      (-)->GND
//    Bateria   (opcional) positivo de la LiPo -> divisor 100k/100k -> A0
// =====================================================================
#include <Adafruit_GFX.h>
#include <Adafruit_ST7735.h>
#include <SPI.h>

#include "pet.h"
#include "icecream.h"
#include "burger.h"
#include "ball.h"

// ---------------------------------------------------------------- Pines
// Se usan los nombres impresos en la placa (A1, D3...). En el Arduino Nano
// ESP32 funcionan tanto con la numeracion "By Arduino pin" (por defecto)
// como con "By GPIO number". Equivalencia GPIO: A1=2 A2=3 A3=4 A4=11
// A5=12 A6=13 D3=6 D4=7 D5=8 D8=17.
#define TFT_MOSI_PIN      A1   // DIN
#define TFT_SCLK_PIN      A2   // CLK
#define TFT_CS_PIN        A3   // CS
#define TFT_DC_PIN        A4   // DC
#define TFT_RST_PIN       A5   // RST
#define TFT_BACKLIGHT_PIN A6   // BL

#define SCROLL_BUTTON_PIN D3
#define SELECT_BUTTON_PIN D4
#define BACK_BUTTON_PIN   D5

#define BUZZER_PIN        D8

// ---------------------------------------------------------------- Bateria
// La PCB lleva un divisor /2 (R1, R2) entre el positivo de la bateria y A0.
// Pon 0 si no montas R1/R2 o no conectas el cable BAT.
#define BATTERY_SENSE_ENABLED 1
#define BATTERY_SENSE_PIN     A0
#define BATTERY_EMPTY_MV      3300
#define BATTERY_FULL_MV       4200
// La pantalla se apaga tras este tiempo sin pulsar nada (0 = nunca).
// Cualquier boton la vuelve a encender; la mascota sigue viva mientras tanto.
#define SCREEN_SLEEP_MS       60000UL

// Si la imagen sale boca abajo en tu carcasa, cambia 0 por 2.
#define DISPLAY_ROTATION  0
// Si ves puntos de colores en los bordes prueba INITR_GREENTAB / INITR_REDTAB.
#define DISPLAY_TAB       INITR_BLACKTAB

Adafruit_ST7735 display(TFT_CS_PIN, TFT_DC_PIN, TFT_MOSI_PIN, TFT_SCLK_PIN, TFT_RST_PIN);

// -------------------------------------------------------------- Colores
#define COLOR_BLACK     ST77XX_BLACK
#define COLOR_WHITE     ST77XX_WHITE
#define COLOR_DARK_GRAY 0x7BEF

enum ButtonPress { NO_BUTTON, SCROLL_BUTTON, SELECT_BUTTON, BACK_BUTTON };

#define PET_SCREEN_COLOR 0xDEDF   // lavanda suave
#define PET_WIDTH  40
#define PET_HEIGHT 40
int petPositionX = 0;
int petPositionY = 0;

enum Screen { TITLE, PET, MENU, STATUS_SCREEN, FOOD, PLAY };
Screen currentScreen = TITLE;

// ---------------------------------------------- Movimiento de la mascota
int petDirection = 1;                         // 1 = derecha, -1 = izquierda
const int petStepSize = 4;                    // pixeles por paso
const unsigned long petStepInterval = 550;    // ms entre pasos
unsigned long lastPetStepTime = 0;

// ------------------------------------------ Colores de la pantalla Estado
#define BAR_EMPTY_COLOR     0xE71C
#define BAR_OUTLINE_COLOR   0x4A49
#define HUNGER_BAR_COLOR    0xFD20   // naranja
#define FUN_BAR_COLOR       0x3D9F   // azul
#define HAPPINESS_BAR_COLOR 0xFB56   // rosa

// ------------------------------------------------------- Texto y sonido
void printCentered(const char *text, int y, int textSize, uint16_t color) {
  display.setTextSize(textSize);
  display.setTextColor(color);
  int textWidth = strlen(text) * 6 * textSize;   // fuente: 6 px por caracter
  display.setCursor((display.width() - textWidth) / 2, y);
  display.print(text);
}

void playBeep() {
  tone(BUZZER_PIN, 1800, 40);
}

void playStartupJingle() {
  const int noteFrequencies[] = { 523, 659, 784, 1047, 1319 };
  const int noteDurations[]   = { 120, 120, 120, 160, 260 };
  for (int i = 0; i < 5; i++) {
    tone(BUZZER_PIN, noteFrequencies[i], noteDurations[i]);
    delay(noteDurations[i] + 30);
  }
  noTone(BUZZER_PIN);
}

// -------------------------------------------------------------- Bateria
// Devuelve 0..100, o -1 si no hay bateria conectada a la medida.
int readBatteryPercent() {
#if BATTERY_SENSE_ENABLED
  long total = 0;
  for (int i = 0; i < 8; i++) total += analogReadMilliVolts(BATTERY_SENSE_PIN);
  long batteryMv = (total / 8) * 2;                 // deshacer el divisor /2
  if (batteryMv < 2500) return -1;                  // cable BAT sin conectar
  long percent = (batteryMv - BATTERY_EMPTY_MV) * 100 / (BATTERY_FULL_MV - BATTERY_EMPTY_MV);
  return percent < 0 ? 0 : (percent > 100 ? 100 : (int)percent);
#else
  return -1;
#endif
}

// Icono pequeno arriba a la derecha; no dibuja nada si no hay bateria.
void drawBatteryIcon(uint16_t backgroundColor) {
  int percent = readBatteryPercent();
  if (percent < 0) return;
  int x = display.width() - 22, y = 3;
  display.fillRect(x, y, 20, 9, backgroundColor);
  display.drawRect(x, y, 17, 9, COLOR_BLACK);
  display.fillRect(x + 17, y + 3, 2, 3, COLOR_BLACK);
  int fillWidth = (13 * percent + 50) / 100;
  if (percent > 0 && fillWidth < 2) fillWidth = 2;
  display.fillRect(x + 2, y + 2, fillWidth, 5, percent <= 15 ? 0xF800 : 0x2DA6);   // rojo si queda poca
}

// ------------------------------------------------------ Ahorro de energia
unsigned long lastActivityTime = 0;
bool screenAsleep = false;

void setBacklight(bool on) {
  digitalWrite(TFT_BACKLIGHT_PIN, on ? HIGH : LOW);
  screenAsleep = !on;
}

// ------------------------------------------------------ Pantalla titulo
void drawTitleScreen() {
  display.fillScreen(COLOR_WHITE);
  printCentered("MI",       36, 2, COLOR_BLACK);
  printCentered("MASCOTA",  60, 2, COLOR_BLACK);
  printCentered("VIRTUAL",  84, 2, COLOR_BLACK);
  printCentered("Pulsa un boton", 136, 1, COLOR_DARK_GRAY);
}

// -------------------------------------------------------------- Botones
const int buttonPins[3] = { SCROLL_BUTTON_PIN, SELECT_BUTTON_PIN, BACK_BUTTON_PIN };
const ButtonPress buttonNames[3] = { SCROLL_BUTTON, SELECT_BUTTON, BACK_BUTTON };
bool previousButtonStates[3] = { HIGH, HIGH, HIGH };

// Devuelve el boton que se ACABA de pulsar (flanco HIGH -> LOW).
ButtonPress getPressedButton() {
  ButtonPress pressed = NO_BUTTON;
  for (int i = 0; i < 3; i++) {
    bool currentState = digitalRead(buttonPins[i]);   // LOW = pulsado
    if (previousButtonStates[i] == HIGH && currentState == LOW && pressed == NO_BUTTON) {
      pressed = buttonNames[i];
    }
    previousButtonStates[i] = currentState;
  }
  if (pressed != NO_BUTTON) delay(25);                // antirrebote
  return pressed;
}

// -------------------------------------------------------------- Sprites
// Dibuja una imagen RGB565; el blanco puro se trata como transparente.
void drawSpriteTransparent(const uint16_t *image, int x, int y, int w, int h) {
  for (int row = 0; row < h; row++) {
    for (int col = 0; col < w; col++) {
      uint16_t color = pgm_read_word(&image[row * w + col]);
      if (color != 0xFFFF) display.drawPixel(x + col, y + row, color);
    }
  }
}

void drawPet() {
  drawSpriteTransparent(epd_bitmap_pet, petPositionX, petPositionY, PET_WIDTH, PET_HEIGHT);
}

void enterPetScreen() {
  display.fillScreen(PET_SCREEN_COLOR);
  petPositionX = (display.width() - PET_WIDTH) / 2;
  petPositionY = (display.height() - PET_HEIGHT) / 2;
  lastPetStepTime = millis();
  drawPet();
  drawBatteryIcon(PET_SCREEN_COLOR);
}

void updatePetMovement() {
  if (millis() - lastPetStepTime < petStepInterval) return;
  lastPetStepTime = millis();

  int oldPositionX = petPositionX;
  petPositionX += petDirection * petStepSize;

  if (petPositionX <= 0) {
    petPositionX = 0;
    petDirection = 1;
  }
  if (petPositionX >= display.width() - PET_WIDTH) {
    petPositionX = display.width() - PET_WIDTH;
    petDirection = -1;
  }

  display.fillRect(oldPositionX, petPositionY, PET_WIDTH, PET_HEIGHT, PET_SCREEN_COLOR);
  drawPet();
}

// ----------------------------------------------------------------- Menu
const char *menuItems[3] = { "Estado", "Comida", "Jugar" };
int selectedMenuItem = 0;
#define MENU_SCREEN_COLOR 0xE5FF   // lila

void drawMenuItem(int itemIndex) {
  int y = 50 + itemIndex * 32;
  bool isSelected = (itemIndex == selectedMenuItem);

  display.fillRect(14, y - 9, display.width() - 28, 26, MENU_SCREEN_COLOR);
  if (isSelected) {
    display.fillRoundRect(14, y - 9, display.width() - 28, 26, 6, COLOR_WHITE);
  }
  printCentered(menuItems[itemIndex], y, 1, COLOR_BLACK);
}

void drawMenuScreen() {
  display.fillScreen(MENU_SCREEN_COLOR);
  printCentered("MENU", 14, 2, COLOR_BLACK);
  for (int i = 0; i < 3; i++) drawMenuItem(i);
}

// --------------------------------------------------------------- Estado
int hunger = 70, fun = 70, happiness = 70;
unsigned long lastStatDropTime = 0;
const unsigned long statDropInterval = 15000;   // cada 15 s

int keepBetween0And100(int value) {
  if (value < 0) return 0;
  if (value > 100) return 100;
  return value;
}

void drawStatBar(int y, const char *label, int value, uint16_t color) {
  display.setTextSize(1);
  display.setTextColor(COLOR_BLACK);
  display.setCursor(14, y);
  display.print(label);

  int barX = 14, barY = y + 11, barWidth = display.width() - 28, barHeight = 12, radius = 6;
  display.fillRoundRect(barX, barY, barWidth, barHeight, radius, BAR_EMPTY_COLOR);

  int fillWidth = (barWidth * value) / 100;
  if (value > 0 && fillWidth < barHeight) fillWidth = barHeight;   // trocito redondeado minimo
  if (fillWidth > barWidth) fillWidth = barWidth;

  if (value > 0) display.fillRoundRect(barX, barY, fillWidth, barHeight, radius, color);
  display.drawRoundRect(barX, barY, barWidth, barHeight, radius, BAR_OUTLINE_COLOR);
}

void drawStatusScreen() {
  display.fillScreen(MENU_SCREEN_COLOR);
  printCentered("ESTADO", 14, 2, COLOR_BLACK);
  drawStatBar(46,  "Hambre",    hunger,    HUNGER_BAR_COLOR);
  drawStatBar(82,  "Diversion", fun,       FUN_BAR_COLOR);
  drawStatBar(118, "Felicidad", happiness, HAPPINESS_BAR_COLOR);
  drawBatteryIcon(MENU_SCREEN_COLOR);
}

// --------------------------------------------------------------- Comida
const int foodCount = 2;
const uint16_t *foodImages[foodCount] = { epd_bitmap_icecream, epd_bitmap_burger };
const char *foodNames[foodCount] = { "Helado", "Hamburguesa" };
int selectedFood = 0;

void drawFoodItem() {
  display.fillRect(0, 44, display.width(), 90, MENU_SCREEN_COLOR);
  drawSpriteTransparent(foodImages[selectedFood], (display.width() - 40) / 2, 58, 40, 40);
  printCentered(foodNames[selectedFood], 110, 1, COLOR_BLACK);
}

void drawFoodScreen() {
  display.fillScreen(MENU_SCREEN_COLOR);
  printCentered("COMIDA", 14, 2, COLOR_BLACK);
  drawFoodItem();
}

const int foodHungerGain[foodCount]    = { 8, 25 };   // helado, hamburguesa
const int foodHappinessGain[foodCount] = { 20, 5 };

void playSelectSound() {
  tone(BUZZER_PIN, 1200, 60);
  delay(70);
  tone(BUZZER_PIN, 1600, 80);
  delay(90);
  noTone(BUZZER_PIN);
}

void playHappySound() {
  const int notes[] = { 784, 988, 1175 };
  for (int i = 0; i < 3; i++) {
    tone(BUZZER_PIN, notes[i], 110);
    delay(130);
  }
  noTone(BUZZER_PIN);
}

void playEatingAnimation(const uint16_t *foodImage) {
  display.fillScreen(PET_SCREEN_COLOR);
  int petX = 14, foodX = 74, y = (display.height() - 40) / 2;
  drawSpriteTransparent(epd_bitmap_pet, petX, y, PET_WIDTH, PET_HEIGHT);
  drawSpriteTransparent(foodImage, foodX, y, 40, 40);
  delay(500);

  for (int bite = 1; bite <= 3; bite++) {
    tone(BUZZER_PIN, 500 + bite * 150, 80);
    int eatenWidth = (40 * bite + 2) / 3;            // 1/3, 2/3 y todo
    display.fillRect(foodX, y, eatenWidth, 40, PET_SCREEN_COLOR);
    delay(450);
  }
  noTone(BUZZER_PIN);
  playHappySound();
}

// ---------------------------------------------------------------- Jugar
void drawPlayScreen() {
  display.fillScreen(MENU_SCREEN_COLOR);
  printCentered("JUGAR", 14, 2, COLOR_BLACK);
  drawSpriteTransparent(epd_bitmap_ball, (display.width() - 40) / 2, 58, 40, 40);
  printCentered("Pelota", 110, 1, COLOR_BLACK);
}

void playBallAnimation() {
  display.fillScreen(PET_SCREEN_COLOR);
  int petX = 14, ballX = 74, groundY = (display.height() - 40) / 2;
  drawSpriteTransparent(epd_bitmap_pet, petX, groundY, PET_WIDTH, PET_HEIGHT);

  const int ballHeights[] = { 0, 30, 0, 30, 0, 30, 0 };   // abajo, arriba, abajo...
  for (int i = 0; i < 7; i++) {
    display.fillRect(ballX, groundY - 30, 40, 70, PET_SCREEN_COLOR);
    drawSpriteTransparent(epd_bitmap_ball, ballX, groundY - ballHeights[i], 40, 40);
    tone(BUZZER_PIN, ballHeights[i] > 0 ? 1400 : 700, 60);
    delay(220);
  }
  noTone(BUZZER_PIN);
  playHappySound();
}

// ================================================================ setup
void setup() {
#if defined(ESP32)
  setCpuFrequencyMhz(80);                  // de sobra para este juego y gasta menos bateria
#endif
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(TFT_BACKLIGHT_PIN, OUTPUT);
  digitalWrite(TFT_BACKLIGHT_PIN, HIGH);

  pinMode(SCROLL_BUTTON_PIN, INPUT_PULLUP);
  pinMode(SELECT_BUTTON_PIN, INPUT_PULLUP);
  pinMode(BACK_BUTTON_PIN, INPUT_PULLUP);

  display.initR(DISPLAY_TAB);
  display.setRotation(DISPLAY_ROTATION);   // vertical: 128 x 160
  display.invertDisplay(false);
  display.setTextWrap(false);

  drawTitleScreen();
  playStartupJingle();
  lastActivityTime = millis();
}

// ================================================================= loop
void loop() {
  ButtonPress pressedButton = getPressedButton();

  // Ahorro de bateria: apagar la retroiluminacion si nadie toca nada.
  if (pressedButton != NO_BUTTON) {
    lastActivityTime = millis();
    if (screenAsleep) {
      setBacklight(true);
      pressedButton = NO_BUTTON;           // esta pulsacion solo despierta la pantalla
    }
  } else if (SCREEN_SLEEP_MS > 0 && !screenAsleep && millis() - lastActivityTime >= SCREEN_SLEEP_MS) {
    setBacklight(false);
  }

  // Los estados bajan 1 punto cada 15 s mientras miras a la mascota.
  if (currentScreen == PET) {
    if (millis() - lastStatDropTime >= statDropInterval) {
      lastStatDropTime = millis();
      hunger    = keepBetween0And100(hunger - 1);
      fun       = keepBetween0And100(fun - 1);
      happiness = keepBetween0And100(happiness - 1);
      drawBatteryIcon(PET_SCREEN_COLOR);
    }
  } else {
    lastStatDropTime = millis();   // el reloj solo corre en la pantalla de la mascota
  }

  switch (currentScreen) {
    case TITLE:
      if (pressedButton != NO_BUTTON) {
        playBeep();
        enterPetScreen();
        currentScreen = PET;
      }
      break;

    case PET:
      updatePetMovement();
      if (pressedButton == SCROLL_BUTTON) {
        playBeep();
        selectedMenuItem = 0;
        drawMenuScreen();
        currentScreen = MENU;
      }
      break;

    case MENU:
      if (pressedButton == SCROLL_BUTTON) {
        playBeep();
        int previousItem = selectedMenuItem;
        selectedMenuItem++;
        if (selectedMenuItem > 2) selectedMenuItem = 0;
        drawMenuItem(previousItem);
        drawMenuItem(selectedMenuItem);
      } else if (pressedButton == SELECT_BUTTON) {
        playBeep();
        if (selectedMenuItem == 0) {
          drawStatusScreen();
          currentScreen = STATUS_SCREEN;
        } else if (selectedMenuItem == 1) {
          selectedFood = 0;
          drawFoodScreen();
          currentScreen = FOOD;
        } else {
          drawPlayScreen();
          currentScreen = PLAY;
        }
      } else if (pressedButton == BACK_BUTTON) {
        playBeep();
        enterPetScreen();
        currentScreen = PET;
      }
      break;

    case STATUS_SCREEN:
      if (pressedButton == BACK_BUTTON) {
        playBeep();
        drawMenuScreen();
        currentScreen = MENU;
      }
      break;

    case FOOD:
      if (pressedButton == SCROLL_BUTTON) {
        playBeep();
        selectedFood++;
        if (selectedFood >= foodCount) selectedFood = 0;
        drawFoodItem();
      } else if (pressedButton == SELECT_BUTTON) {
        playSelectSound();
        hunger    = keepBetween0And100(hunger + foodHungerGain[selectedFood]);
        happiness = keepBetween0And100(happiness + foodHappinessGain[selectedFood]);
        playEatingAnimation(foodImages[selectedFood]);
        enterPetScreen();
        currentScreen = PET;
      } else if (pressedButton == BACK_BUTTON) {
        playBeep();
        drawMenuScreen();
        currentScreen = MENU;
      }
      break;

    case PLAY:
      if (pressedButton == SELECT_BUTTON) {
        playSelectSound();
        fun       = keepBetween0And100(fun + 15);
        happiness = keepBetween0And100(happiness + 15);
        playBallAnimation();
        enterPetScreen();
        currentScreen = PET;
      } else if (pressedButton == BACK_BUTTON) {
        playBeep();
        drawMenuScreen();
        currentScreen = MENU;
      }
      break;
  }
}
