#define CAMERA_MODEL_ESP32S3_EYE
#include <Arduino.h>
#include "esp_camera.h"
#include "camera_pins.h"

// ---------------------------
// PARAMETRI CAMERA
// ---------------------------
#define CAM_WIDTH   160
#define CAM_HEIGHT  120

#define LINE_Y (CAM_HEIGHT * 2 / 3)  // riga da analizzare (80)

// Threshold luma per linea nera
int LUMA_THRESHOLD = 80;     // puoi regolare tra 60–120

// ---------------------------
// PID
// ---------------------------
float Kp = 1.2;
float Ki = 0.5;
float Kd = 0.35;

float pid_integrale = 0.0;
float pid_ultimo_errore = 0.0;

// ---------------------------
// Luma da RGB565 → intensità
// ---------------------------
static inline uint8_t luma_from_rgb565(uint16_t pix) {
  uint8_t r = ((pix >> 11) & 0x1F) << 3;
  uint8_t g = ((pix >> 5) & 0x3F) << 2;
  uint8_t b = (pix & 0x1F) << 3;
  return (r * 3 + g * 6 + b) / 10;
}

// ---------------------------
// Trova la linea nera sulla riga Y
// ---------------------------
bool trova_linea(camera_fb_t *fb, int y, int &x_sx, int &x_dx, int &x_c) {
  int sx = -1, dx = -1;

  // Trova bordo sinistro
  for (int x = 0; x < CAM_WIDTH; x++) {
    int idx = (y * CAM_WIDTH + x) * 2;
    uint16_t pix = fb->buf[idx] | (fb->buf[idx+1] << 8);
    if (luma_from_rgb565(pix) < LUMA_THRESHOLD) {
      sx = x;
      break;
    }
  }

  // Trova bordo destro
  for (int x = CAM_WIDTH - 1; x >= 0; x--) {
    int idx = (y * CAM_WIDTH + x) * 2;
    uint16_t pix = fb->buf[idx] | (fb->buf[idx+1] << 8);
    if (luma_from_rgb565(pix) < LUMA_THRESHOLD) {
      dx = x;
      break;
    }
  }

  if (sx >= 0 && dx >= 0 && dx > sx) {
    x_sx = sx;
    x_dx = dx;
    x_c = (sx + dx) / 2;
    return true;
  }

  return false;
}

// ---------------------------
// PID
// ---------------------------
float pid_calcola(float errore) {
  pid_integrale += errore;
  float derivata = errore - pid_ultimo_errore;

  float output = Kp * errore + Ki * pid_integrale + Kd * derivata;
  pid_ultimo_errore = errore;

  return output;
}

// ---------------------------
// Setup camera
// ---------------------------
bool setup_camera() {
  camera_config_t config = {
    .pin_pwdn = PWDN_GPIO_NUM,
    .pin_reset = RESET_GPIO_NUM,
    .pin_xclk = XCLK_GPIO_NUM,
    .pin_sscb_sda = SIOD_GPIO_NUM,
    .pin_sscb_scl = SIOC_GPIO_NUM,
    .pin_d7 = Y9_GPIO_NUM,
    .pin_d6 = Y8_GPIO_NUM,
    .pin_d5 = Y7_GPIO_NUM,
    .pin_d4 = Y6_GPIO_NUM,
    .pin_d3 = Y5_GPIO_NUM,
    .pin_d2 = Y4_GPIO_NUM,
    .pin_d1 = Y3_GPIO_NUM,
    .pin_d0 = Y2_GPIO_NUM,
    .pin_vsync = VSYNC_GPIO_NUM,
    .pin_href = HREF_GPIO_NUM,
    .pin_pclk = PCLK_GPIO_NUM,

    .xclk_freq_hz = 20000000,
    .ledc_timer = LEDC_TIMER_0,
    .ledc_channel = LEDC_CHANNEL_0,

    .pixel_format = PIXFORMAT_RGB565,
    .frame_size = FRAMESIZE_QQVGA,   // 160×120
    .jpeg_quality = 12,
    .fb_count = 1
  };

  return (esp_camera_init(&config) == ESP_OK);
}

// ---------------------------
// SETUP
// ---------------------------
void setup() {
  Serial.begin(115200);
  delay(1200);

  if (!setup_camera()) {
    Serial.println("ERRORE CAMERA");
    while (1);
  }

  Serial.println("Camera pronta");
}

// ---------------------------
// LOOP
// ---------------------------
void loop() {
  camera_fb_t *fb = esp_camera_fb_get();
  if (!fb) return;

  int sx, dx, c;

  bool ok = trova_linea(fb, LINE_Y, sx, dx, c);
  esp_camera_fb_return(fb);

  float errore_norm = 0.0;

  if (ok) {
    int centro = CAM_WIDTH / 2;
    int errore = c - centro;      // errore in pixel

    // Normalizzazione -1…+1 per PID più stabile
    errore_norm = (float)errore / (CAM_WIDTH / 2);
  }

  // PID interno (precisione float -->
  float correzione_pid = pid_calcola(errore_norm);

  // ---------------------------
  // SCALING OUTPUT 0…100
  // ---------------------------
  float corr = correzione_pid;

  // clamp interno per sicurezza
  if (corr < -1.0) corr = -1.0;
  if (corr >  1.0) corr =  1.0;

  // SCALA finale: -1…+1  →  0…100
  int output = (corr + 1.0) * 50.0;  // 0=SX, 50=centro, 100=DX

  // clamp finale
  if (output < 0) output = 0;
  if (output > 100) output = 100;

  // ---------------------------
  // INVIO STRINGA
  // ---------------------------
  Serial.printf("<%d,0,1,40,0>\n", output);

  delay(50);
}
