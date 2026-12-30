# SH4, buoc 2 (sau va_rung_sh4.py): lay lai do manh tung motor ma ban PC bo di.
# Game goi 0x553CB0(may, motor 1|2, manh 0..255, dai float) / 0x553CD0(may, motor) / 0x553CF0() -> boc bang -Wl,--wrap, khong phai recomp lai.
# Dung: python3 va_rung_sh4b.py <src>
import sys, shutil
r = sys.argv[1]; f = r + '/src/win32/dinput.c'; s = open(f, encoding='utf-8').read()
if '__wrap_sub_00553CB0' in s: print('da va roi'); sys.exit()
shutil.copy(f, f + '.bak-20261224z')
a = '    SDL_GameControllerRumble(c, v, v, mag ? ms : 0);\n}\n'; assert s.count(a) == 1
s = s.replace(a, '''    if (!mag) motor_manh[1] = motor_manh[2] = 0;
    else if (motor_manh[1] | motor_manh[2]) { motor_gui(c); return; }
    SDL_GameControllerRumble(c, v, v, mag ? ms : 0);
}
''')
b = 'static void rumble(uint32_t mag, uint32_t dur_us) {\n'; assert s.count(b) == 1
s = s.replace(b, '''/* Me 24/12: do manh that cua 2 motor (ban PC chi con bat/tat). 1 = nang (tram), 2 = nhe (cao) */
static uint32_t motor_manh[3];
static void motor_gui(SDL_GameController *c) {
    uint32_t n = motor_manh[1], m = motor_manh[2], t = n > m * 2 / 5 ? n : m * 2 / 5, k = m > n * 2 / 5 ? m : n * 2 / 5;
    SDL_GameControllerRumble(c, (uint16_t)(t * 257), (uint16_t)(k * 257), t | k ? 10000 : 0);
}
''' + b)
s += '''
#ifdef __SWITCH__
/* Me 24/12: loi goi rung cua game, xem va_rung_sh4b.py */
void rung_hd_ten(const char *ten, int a, int b);
void __real_sub_00553CB0(void); void __real_sub_00553CD0(void); void __real_sub_00553CF0(void);
void __wrap_sub_00553CB0(void) {
    uint32_t i = MEM32(g_esp + 8), manh = MEM32(g_esp + 12) & 0xFF; float dai; memcpy(&dai, GPTR(g_esp + 16), 4);
    if (i == 2 && manh) manh = manh < 192 ? 192 : manh;  /* motor nho PS2 chi co 0/1 */
    if (i == 1 || i == 2) { motor_manh[i] = manh; rung_hd_ten(i == 1 ? "motor1" : "motor2", (int)manh, (int)dai); }
    __real_sub_00553CB0();  /* bat neu dang tat; tu gui muc moi */
    SDL_GameController *c = get_pad();
    if (c && !ff_muted && (i == 1 || i == 2)) motor_gui(c);
}
void __wrap_sub_00553CD0(void) {
    uint32_t i = MEM32(g_esp + 8);
    if (i == 1 || i == 2) {
        uint32_t cu = motor_manh[i]; motor_manh[i] = 0;
        if (motor_manh[3 - i]) {  /* motor kia con chay: chi ha motor nay, ham goc se tat ca hai */
            SDL_GameController *c = get_pad();
            if (cu && c && !ff_muted) motor_gui(c);
            g_esp += 4; return;
        }
    }
    __real_sub_00553CD0();
}
void __wrap_sub_00553CF0(void) { motor_manh[1] = motor_manh[2] = 0; __real_sub_00553CF0(); }
#endif
'''
open(f, 'w', encoding='utf-8').write(s)
g = r + '/CMakeLists.txt'; t = open(g, encoding='utf-8').read(); shutil.copy(g, g + '.bak-20261224z'); w = '-Wl,--wrap=hidSendVibrationValues'; assert t.count(w) >= 1
open(g, 'w', encoding='utf-8').write(t.replace(w, w + ' -Wl,--wrap=sub_00553CB0 -Wl,--wrap=sub_00553CD0 -Wl,--wrap=sub_00553CF0', 1)); print('va xong')
