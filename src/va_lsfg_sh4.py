"""va_lsfg_sh4.py <src>: ghep lsfg_switch (OpenGL) + FPS Status Monitor vao sh4-nx 0.01 (cutarev). Lam lai tu ban goc ~/hoc/sh4-nx."""
import sys, os, shutil
R = sys.argv[1]; G = os.path.expanduser('~/hoc/sh4-nx'); LSW = '/mnt/c/port/tools/lsfg/lsfg_switch'; CF = os.path.expanduser('~/cf_lsfg/kit/host-switch')
def sua(path, pairs):
    t = open(f'{G}/{path}', encoding='utf-8').read()
    for a, b in pairs:
        assert t.count(a) == 1, f'{path}: {t.count(a)} lan {a[:60]!r}'
        t = t.replace(a, b)
    open(f'{R}/{path}', 'w', encoding='utf-8').write(t); print('va', path)
sua('src/d3d8/d3d8.c', [
 ('METHOD(dev_Present, 5) {\n', 'int sh4_lsfg_present(GLuint fbo, GLuint tex, int w, int h, int dx, int dy, int dw, int dh);  /* lsfg_sh4.c */\n\nMETHOD(dev_Present, 5) {\n'),
 ('    SDL_GL_SwapWindow(rt_window);\n    static Uint64 stat_t0;', '    sh4_lsfg_present(dev->fbo, bb->tex, bb->w, bb->h, dx, dy, dw, dh);  /* khung sinh truoc, khung that sau */\n    static Uint64 stat_t0;'),
])
open(f'{R}/src/d3d8/lsfg_sh4.c', 'w').write(r'''/* LSFG cho sh4-nx (Me 21/12/2026): lsfg_switch nhanh OpenGL. Goi khi khung that da blit vao backbuffer cua so.
 * Cau hinh: sdmc:/switch/sh4-nx/lsfg.ini, khong co thi sdmc:/config/lsfg/lsfg.ini. Log: sh4-lsfg.log. */
#include "d3d8.h"
#include <stdarg.h>
#include <time.h>
#include <lsfg_switch.h>

void cf_overlay_beat(uint32_t w, uint32_t h);
static uint64_t extra;
uint64_t lsw_extra_presented(void) { return __atomic_load_n(&extra, __ATOMIC_RELAXED); }

static FILE *lg;
static void say(const char *fmt, ...) {
    if (!lg) lg = fopen("sdmc:/switch/sh4-nx/sh4-lsfg.log", "w");
    if (!lg) return;
    va_list ap;
    va_start(ap, fmt);
    vfprintf(lg, fmt, ap);
    va_end(ap);
    fputc('\n', lg);
    fflush(lg);
}
static void lsw_say(int level, const char *msg) { say("[lsfg %d] %s", level, msg); }

static double now_s(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

static LswGl *g;
static GLuint fb_draw, fb_read;
static GLuint tq[4];
static int tq_i, tq_n;
static double gpu_ms;
static int gpu_k;

/* chep 1 texture (hang 0 = tren cung, kieu D3D) len cua so */
static void to_window(GLuint fbo, GLuint tex, int w, int h, int dx, int dy, int dw, int dh) {
    glBindFramebuffer(GL_READ_FRAMEBUFFER, fbo);
    glFramebufferTexture2D(GL_READ_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, tex, 0);
    glBindFramebuffer(GL_DRAW_FRAMEBUFFER, 0);
    glClear(GL_COLOR_BUFFER_BIT);
    glBlitFramebuffer(0, 0, w, h, dx, dy + dh, dx + dw, dy, GL_COLOR_BUFFER_BIT, GL_LINEAR);
}

int sh4_lsfg_present(GLuint fbo, GLuint tex, int w, int h, int dx, int dy, int dw, int dh) {
    static int state;  /* 0 chua thu, 1 chay, -1 tat */
    static uint64_t real, gen, skip;
    static double t0;
    int ww, wh, shown = 0;
    SDL_GL_GetDrawableSize(rt_window, &ww, &wh);
    if (!state) {
        lsw_set_log(lsw_say);
        lsw_set_port_folder("sdmc:/switch/sh4-nx");
        if (lsw_load_config("sdmc:/switch/sh4-nx/lsfg.ini") != 0) lsw_load_config(NULL);
        say("GL: %s / %s, cua so %dx%d, game %dx%d", glGetString(GL_RENDERER), glGetString(GL_VERSION), ww, wh, w, h);
        char err[256] = "";
        double a = now_s();
        lsw_set_docked(wh > 720);
        g = lsw_gl_create(ww, wh, err, sizeof err);
        state = g ? 1 : -1;
        while (glGetError()) {}
        say("LSFG %s %ux%u (%.1f s) %s", g ? "BAT" : "TAT", lsw_gl_width(g), lsw_gl_height(g), now_s() - a, err);
        glGenFramebuffers(1, &fb_draw);
        glGenFramebuffers(1, &fb_read);
        t0 = now_s();
    }
    real++;
    if (state == 1) {
        LswPlan p = lsw_schedule(now_s(), true, true);
        if (p.reset_history) lsw_gl_reset(g);
        if (p.passthrough || !p.update_history) {
            skip++;
        } else {
            glBindFramebuffer(GL_READ_FRAMEBUFFER, fbo);
            glFramebufferTexture2D(GL_READ_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, tex, 0);
            glBindFramebuffer(GL_DRAW_FRAMEBUFFER, fb_draw);
            glFramebufferTexture2D(GL_DRAW_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, lsw_gl_input_texture(g), 0);
            glBlitFramebuffer(0, 0, w, h, 0, 0, lsw_gl_width(g), lsw_gl_height(g), GL_COLOR_BUFFER_BIT, GL_LINEAR);
            lsw_gl_run(g);
            if (lsw_gl_ready(g) && p.count > 0) {
                to_window(fb_read, lsw_gl_generated_texture(g, 0), lsw_gl_width(g), lsw_gl_height(g), dx, dy, dw, dh);
                SDL_GL_SwapWindow(rt_window);
                to_window(fbo, tex, w, h, dx, dy, dw, dh);
                shown = 1;
                gen++;
                __atomic_add_fetch(&extra, 1, __ATOMIC_RELAXED);
            } else {
                to_window(fbo, tex, w, h, dx, dy, dw, dh);
            }
        }
    }
    double s0 = now_s();
    static double wait_ms;
    SDL_GL_SwapWindow(rt_window);
    wait_ms += (now_s() - s0) * 1000;
    cf_overlay_beat(w, h);
    double t = now_s();
    if (t - t0 >= 10) {
        GLenum e = glGetError();
        say("[lsfg-dem] %.1f s: khung that %llu (%.1f fps), LSFG hien %llu, bo qua %llu -> hien thi %.1f fps | cho swap %.1f ms/khung, GL loi 0x%x",
            t - t0, (unsigned long long)real, real / (t - t0), (unsigned long long)gen, (unsigned long long)skip,
            (real + gen) / (t - t0), wait_ms / real, e);
        real = gen = skip = 0;
        wait_ms = 0;
        t0 = t;
    }
    return shown;
}
''')
sua('CMakeLists.txt', [
 ('project(sh4nx C)', 'project(sh4nx C CXX)'),
 ('  nx_generate_nacp(sh4.nacp', f'''  # LSFG (Me 21/12/2026)
  set(LSFG_SWITCH_DEKO3D OFF CACHE BOOL "" FORCE)
  set(LSFG_SWITCH_VULKAN OFF CACHE BOOL "" FORCE)
  set(LSFG_SWITCH_GL ON CACHE BOOL "" FORCE)
  add_subdirectory("{LSW}" lsfg_switch)
  target_sources(sh4 PRIVATE src/switch/switch_saltynx.cpp src/switch/cf_overlay.cpp)
  target_include_directories(sh4 PRIVATE src/switch "{LSW}/include")
  target_compile_features(sh4 PRIVATE cxx_std_20)
  target_link_libraries(sh4 PRIVATE lsfg_switch EGL glapi drm_nouveau stdc++)
  nx_generate_nacp(sh4.nacp'''),
])
sua('src/d3d8/gl.h', [('    X(__typeof__(&glGetString), glGetString) \\\n', '    X(__typeof__(&glGetString), glGetString) \\\n    X(__typeof__(&glGetError), glGetError) \\\n'), ('#define glGetString p_glGetString\n', '#define glGetString p_glGetString\n#define glGetError p_glGetError\n')])
S = f'{R}/src/switch'; os.makedirs(f'{S}/rex/ui', exist_ok=True)
for f in ('switch_saltynx.cpp', 'cf_overlay.cpp'): shutil.copy(f'{CF}/{f}', S)
shutil.copy(f'{CF}/compat/rex/platform.h', f'{S}/rex/'); shutil.copy(f'{CF}/compat/rex/ui/switch_saltynx.h', f'{S}/rex/ui/')
print('XONG')