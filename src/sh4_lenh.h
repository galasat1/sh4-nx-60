/* sh4_lenh.h : cong lenh thu cua Me. Chi song khi co sdmc:/config/lay_mau/co_lenh.txt luc mo game.
 * Moi 30 khung doc roi xoa sdmc:/config/lay_mau/lenh.txt:
 *   den <khu> <phong>      nhay toi khu/phong (goi ham chuyen canh cua game, 0x4F72B0)
 *   ghi <va hex> <gt hex>  ghi 1 dword;  xem <va hex> <so dword>  in ra log */
static int lenh_bat(void) {
    static int b = -1;
    if (b < 0) { FILE *f = fopen("sdmc:/config/lay_mau/co_lenh.txt", "r"); b = f != NULL; if (f) fclose(f); }
    return b;
}
static void lenh_chay(void) {
    static unsigned k, khu = ~0u, phong = ~0u;
    if (!lenh_bat()) return;
    if (MEM32(0xFD5A90) != khu || MEM32(0xFD5A94) != phong) {
        khu = MEM32(0xFD5A90); phong = MEM32(0xFD5A94);
        rt_log("[lenh] khung %d: khu %u phong %u", rt_frame, khu, phong);
    }
    if (++k % 30) return;
    FILE *f = fopen("sdmc:/config/lay_mau/lenh.txt", "r");
    if (!f) return;
    char d[128];
    while (fgets(d, sizeof d, f)) {
        unsigned a, b;
        if (sscanf(d, "den %u %u", &a, &b) == 2) {
            uint32_t t[2] = {a, b};
            guest_call(0x4F72B0, 2, t, 0);
            rt_log("[lenh] den khu %u phong %u", a, b);
        } else if (sscanf(d, "ghi %x %x", &a, &b) == 2) {
            rt_log("[lenh] ghi %08X: %08X -> %08X", a, MEM32(a), b); MEM32(a) = b;
        } else if (sscanf(d, "xem %x %u", &a, &b) == 2) {
            for (unsigned i = 0; i < b && i < 64; i++) rt_log("[lenh] %08X = %08X (%g)", a + 4 * i, MEM32(a + 4 * i), (double)MEMF(a + 4 * i));
        }
    }
    fclose(f);
    remove("sdmc:/config/lay_mau/lenh.txt");
}
