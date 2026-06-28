/*
 * HitboxSplit custom board config for GP2040-CE.
 *
 * Source of truth:
 * - D:\zkr\WorkSpace\hitbox\plan.md
 * - D:\zkr\WorkSpace\hitbox\firmware\configs\hitbox-split-gp2040ce-plan.md
 */

#ifndef HITBOX_SPLIT_CONFIG_H_
#define HITBOX_SPLIT_CONFIG_H_

#include "enums.pb.h"
#include "class/hid/hid.h"

#define BOARD_CONFIG_LABEL "Hitbox Split"

// Main pin mapping configuration.
// Physical switch refs match the current split PCB plan.
//
// Ref   Net          GPIO  Logical action
// SW1   LEFT         GP27  Left
// SW2   DOWN         GP26  Down
// SW3   RIGHT        GP15  Right
// SW4   UP           GP14  Up
// SW5   OPT_UP_L     GP29  Up duplicate
// SW6   AUX_LEFT     GP28  S1 / Select / Back
// SW7   SQUARE       GP7   B3 / Square / X
// SW8   TRIANGLE     GP6   B4 / Triangle / Y
// SW9   R1           GP5   R1
// SW10  L1           GP4   L1
// SW11  CROSS        GP11  B1 / Cross / A
// SW12  CIRCLE       GP10  B2 / Circle / B
// SW13  R2           GP9   R2
// SW14  L2           GP8   L2
// SW15  OPT_UP_R     GP3   Up duplicate
// SW16  OPT_2        GP2   S2 / Start / Options
#define GPIO_PIN_27 GpioAction::BUTTON_PRESS_LEFT
#define GPIO_PIN_26 GpioAction::BUTTON_PRESS_DOWN
#define GPIO_PIN_15 GpioAction::BUTTON_PRESS_RIGHT
#define GPIO_PIN_14 GpioAction::BUTTON_PRESS_UP
#define GPIO_PIN_29 GpioAction::BUTTON_PRESS_UP
#define GPIO_PIN_28 GpioAction::BUTTON_PRESS_S1
#define GPIO_PIN_07 GpioAction::BUTTON_PRESS_B3
#define GPIO_PIN_06 GpioAction::BUTTON_PRESS_B4
#define GPIO_PIN_05 GpioAction::BUTTON_PRESS_R1
#define GPIO_PIN_04 GpioAction::BUTTON_PRESS_L1
#define GPIO_PIN_11 GpioAction::BUTTON_PRESS_B1
#define GPIO_PIN_10 GpioAction::BUTTON_PRESS_B2
#define GPIO_PIN_09 GpioAction::BUTTON_PRESS_R2
#define GPIO_PIN_08 GpioAction::BUTTON_PRESS_L2
#define GPIO_PIN_03 GpioAction::BUTTON_PRESS_UP
#define GPIO_PIN_02 GpioAction::BUTTON_PRESS_S2

// Leave GP0/GP1 reserved for future expansion.

// Keyboard mapping configuration.
#define KEY_DPAD_UP     HID_KEY_ARROW_UP
#define KEY_DPAD_DOWN   HID_KEY_ARROW_DOWN
#define KEY_DPAD_RIGHT  HID_KEY_ARROW_RIGHT
#define KEY_DPAD_LEFT   HID_KEY_ARROW_LEFT
#define KEY_BUTTON_B1   HID_KEY_SHIFT_LEFT
#define KEY_BUTTON_B2   HID_KEY_Z
#define KEY_BUTTON_R2   HID_KEY_X
#define KEY_BUTTON_L2   HID_KEY_V
#define KEY_BUTTON_B3   HID_KEY_CONTROL_LEFT
#define KEY_BUTTON_B4   HID_KEY_ALT_LEFT
#define KEY_BUTTON_R1   HID_KEY_SPACE
#define KEY_BUTTON_L1   HID_KEY_C
#define KEY_BUTTON_S1   HID_KEY_5
#define KEY_BUTTON_S2   HID_KEY_1
#define KEY_BUTTON_L3   HID_KEY_EQUAL
#define KEY_BUTTON_R3   HID_KEY_MINUS
#define KEY_BUTTON_A1   HID_KEY_9
#define KEY_BUTTON_A2   HID_KEY_F2
#define KEY_BUTTON_FN   -1

// OLED/I2C. Hardware powers OLED VCC from 3V3.
#define HAS_I2C_DISPLAY 1
#ifdef I2C0_ENABLED
#undef I2C0_ENABLED
#endif
#ifdef I2C0_PIN_SDA
#undef I2C0_PIN_SDA
#endif
#ifdef I2C0_PIN_SCL
#undef I2C0_PIN_SCL
#endif
#define I2C0_ENABLED 1
#define I2C0_PIN_SDA 13
#define I2C0_PIN_SCL 12

#define BUTTON_LAYOUT BUTTON_LAYOUT_STICKLESS
#define BUTTON_LAYOUT_RIGHT BUTTON_LAYOUT_STICKLESSB

#endif
