/* gl_dem.h - dem trang thai OpenGL cho sh4-nx (Me 25/12/2026): chi goi GL khi gia tri that su doi. Hinh khong doi.
 * Ghi de cac macro p_gl* cua gl.h trong file .c nao include no SAU d3d8.h. Bien nam o d3d8.c (GL_DEM_CHU).
 * Sau khi ma ngoai (LSFG, present) dung GL: goi dem_quen() de lan sau gui lai tat ca. */
#pragma once
#include <string.h>
#define DEM_ATTR 16
#define DEM_UNIT 32
typedef struct { GLint size; GLenum type; GLboolean norm; GLsizei stride; const void *ptr; GLuint buf; } DemAttr;
typedef struct {
    uint8_t cap[10];                 /* 0 tat, 1 bat, 2 chua biet */
    uint8_t co[20];                  /* da biet gia tri trong v[] chua */
    double v[20][4];
    GLuint unit, tex2d[DEM_UNIT], cube[DEM_UNIT], samp[DEM_UNIT], prog, vb, ib;
    uint8_t attr_on[DEM_ATTR], attr_co[DEM_ATTR];
    DemAttr attr[DEM_ATTR];
} Dem;
typedef struct { uint32_t goi, bo, ve, up, up_byte, vb, vb_byte, uni_byte; } DemSo;
extern Dem dem; extern DemSo dem_so;
void dem_quen(void);
#define DEM_LA 0xFFFFFFFFu
static inline int dem_v(int k, double a, double b, double c, double d) {  /* 1 = doi, phai goi GL */
    double *v = dem.v[k];
    if (dem.co[k] && v[0] == a && v[1] == b && v[2] == c && v[3] == d) { dem_so.bo++; return 0; }
    dem.co[k] = 1; v[0] = a; v[1] = b; v[2] = c; v[3] = d; dem_so.goi++; return 1;
}
static inline int dem_cap(GLenum c) {
    switch (c) { case GL_DEPTH_TEST: return 0; case GL_BLEND: return 1; case GL_CULL_FACE: return 2; case GL_STENCIL_TEST: return 3;
    case GL_POLYGON_OFFSET_FILL: return 4; case GL_DEPTH_CLAMP: return 5; case GL_SCISSOR_TEST: return 6; default: return -1; }
}
static inline void dem_bat(GLenum c, int on) {
    int k = dem_cap(c);
    if (k >= 0 && dem.cap[k] == on) { dem_so.bo++; return; }
    if (k >= 0) dem.cap[k] = on;
    dem_so.goi++; if (on) p_glEnable(c); else p_glDisable(c);
}
static inline void dem_active(GLenum u) { u -= GL_TEXTURE0; if (dem.unit != u) { dem.unit = u; dem_so.goi++; p_glActiveTexture(GL_TEXTURE0 + u); } }
static inline void dem_bindtex(GLenum tg, GLuint t) {
    GLuint *c = dem.unit < DEM_UNIT ? (tg == GL_TEXTURE_2D ? &dem.tex2d[dem.unit] : tg == GL_TEXTURE_CUBE_MAP ? &dem.cube[dem.unit] : NULL) : NULL;
    if (c && *c == t) { dem_so.bo++; return; }
    if (c) *c = t;
    dem_so.goi++; p_glBindTexture(tg, t);
}
static inline void dem_tex(int unit, GLenum tg, GLuint t) {
    if ((tg == GL_TEXTURE_2D ? dem.tex2d : dem.cube)[unit] == t) { dem_so.bo++; return; }
    dem_active(GL_TEXTURE0 + unit); dem_bindtex(tg, t);
}
static inline void dem_xoatex(GLsizei n, const GLuint *t) {
    for (int i = 0; i < n; i++) for (int u = 0; u < DEM_UNIT; u++) { if (dem.tex2d[u] == t[i]) dem.tex2d[u] = DEM_LA; if (dem.cube[u] == t[i]) dem.cube[u] = DEM_LA; }
    p_glDeleteTextures(n, t);
}
static inline void dem_bindbuf(GLenum tg, GLuint b) {
    GLuint *c = tg == GL_ARRAY_BUFFER ? &dem.vb : tg == GL_ELEMENT_ARRAY_BUFFER ? &dem.ib : NULL;
    if (c && *c == b) { dem_so.bo++; return; }
    if (c) *c = b;
    dem_so.goi++; p_glBindBuffer(tg, b);
}
static inline void dem_xoabuf(GLsizei n, const GLuint *b) {
    for (int i = 0; i < n; i++) {
        if (dem.vb == b[i]) dem.vb = DEM_LA;
        if (dem.ib == b[i]) dem.ib = DEM_LA;
        for (int a = 0; a < DEM_ATTR; a++) if (dem.attr[a].buf == b[i]) dem.attr_co[a] = 0;
    }
    p_glDeleteBuffers(n, b);
}
static inline void dem_attr_on(GLuint i, int on) {
    if (i < DEM_ATTR) { if (dem.attr_on[i] == on) { dem_so.bo++; return; } dem.attr_on[i] = on; }
    dem_so.goi++; if (on) p_glEnableVertexAttribArray(i); else p_glDisableVertexAttribArray(i);
}
static inline void dem_attr(GLuint i, GLint size, GLenum type, GLboolean norm, GLsizei stride, const void *ptr) {
    DemAttr *a = &dem.attr[i & 15];
    if (dem.attr_co[i & 15] && dem.vb != DEM_LA && a->buf == dem.vb && a->size == size && a->type == type && a->norm == norm && a->stride == stride && a->ptr == ptr) { dem_so.bo++; return; }
    a->size = size; a->type = type; a->norm = norm; a->stride = stride; a->ptr = ptr; a->buf = dem.vb; dem.attr_co[i & 15] = 1;
    dem_so.goi++; p_glVertexAttribPointer(i, size, type, norm, stride, ptr);
}
static inline void dem_prog(GLuint p) { if (dem.prog == p) { dem_so.bo++; return; } dem.prog = p; dem_so.goi++; p_glUseProgram(p); }
static inline void dem_samp(GLuint u, GLuint s) { if (dem.samp[u & 31] == s) { dem_so.bo++; return; } dem.samp[u & 31] = s; dem_so.goi++; p_glBindSampler(u, s); }
#undef glEnable
#undef glDisable
#undef glActiveTexture
#undef glBindTexture
#undef glDeleteTextures
#undef glBindBuffer
#undef glDeleteBuffers
#undef glEnableVertexAttribArray
#undef glDisableVertexAttribArray
#undef glVertexAttribPointer
#undef glUseProgram
#undef glBindSampler
#undef glDepthFunc
#undef glDepthMask
#undef glBlendFuncSeparate
#undef glBlendEquation
#undef glFrontFace
#undef glCullFace
#undef glStencilFunc
#undef glStencilMask
#undef glStencilOpSeparate
#undef glColorMask
#undef glPolygonMode
#undef glPolygonOffset
#undef glViewport
#undef glDepthRange
#undef glScissor
#define glEnable(c) dem_bat(c, 1)
#define glDisable(c) dem_bat(c, 0)
#define glActiveTexture dem_active
#define glBindTexture dem_bindtex
#define glDeleteTextures dem_xoatex
#define glBindBuffer dem_bindbuf
#define glDeleteBuffers dem_xoabuf
#define glEnableVertexAttribArray(i) dem_attr_on(i, 1)
#define glDisableVertexAttribArray(i) dem_attr_on(i, 0)
#define glVertexAttribPointer dem_attr
#define glUseProgram dem_prog
#define glBindSampler dem_samp
#define glDepthFunc(a) do { GLenum a_ = (a); if (dem_v(0, a_, 0, 0, 0)) p_glDepthFunc(a_); } while (0)
#define glDepthMask(a) do { int a_ = !!(a); if (dem_v(1, a_, 0, 0, 0)) p_glDepthMask(a_); } while (0)
#define glBlendFuncSeparate(a, b, c, d) do { GLenum a_ = (a), b_ = (b), c_ = (c), d_ = (d); if (dem_v(2, a_, b_, c_, d_)) p_glBlendFuncSeparate(a_, b_, c_, d_); } while (0)
#define glBlendEquation(a) do { GLenum a_ = (a); if (dem_v(3, a_, 0, 0, 0)) p_glBlendEquation(a_); } while (0)
#define glFrontFace(a) do { GLenum a_ = (a); if (dem_v(4, a_, 0, 0, 0)) p_glFrontFace(a_); } while (0)
#define glCullFace(a) do { GLenum a_ = (a); if (dem_v(5, a_, 0, 0, 0)) p_glCullFace(a_); } while (0)
#define glStencilFunc(a, b, c) do { GLenum a_ = (a); GLint b_ = (b); GLuint c_ = (c); if (dem_v(6, a_, b_, c_, 0)) p_glStencilFunc(a_, b_, c_); } while (0)
#define glStencilMask(a) do { GLuint a_ = (a); if (dem_v(7, a_, 0, 0, 0)) p_glStencilMask(a_); } while (0)
#define glStencilOpSeparate(f, a, b, c) do { GLenum f_ = (f), a_ = (a), b_ = (b), c_ = (c); if (dem_v(8, f_, a_, b_, c_)) p_glStencilOpSeparate(f_, a_, b_, c_); } while (0)
#define glColorMask(a, b, c, d) do { int a_ = !!(a), b_ = !!(b), c_ = !!(c), d_ = !!(d); if (dem_v(9, a_, b_, c_, d_)) p_glColorMask(a_, b_, c_, d_); } while (0)
#define glPolygonMode(a, b) do { GLenum a_ = (a), b_ = (b); if (dem_v(10, a_, b_, 0, 0)) p_glPolygonMode(a_, b_); } while (0)
#define glPolygonOffset(a, b) do { float a_ = (a), b_ = (b); if (dem_v(11, a_, b_, 0, 0)) p_glPolygonOffset(a_, b_); } while (0)
#define glViewport(a, b, c, d) do { int a_ = (a), b_ = (b), c_ = (c), d_ = (d); if (dem_v(12, a_, b_, c_, d_)) p_glViewport(a_, b_, c_, d_); } while (0)
#define glDepthRange(a, b) do { double a_ = (a), b_ = (b); if (dem_v(13, a_, b_, 0, 0)) p_glDepthRange(a_, b_); } while (0)
#define glScissor(a, b, c, d) do { int a_ = (a), b_ = (b), c_ = (c), d_ = (d); if (dem_v(14, a_, b_, c_, d_)) p_glScissor(a_, b_, c_, d_); } while (0)
#ifdef GL_DEM_CHU
Dem dem; DemSo dem_so;
void dem_quen(void) {
    memset(dem.cap, 2, sizeof dem.cap); memset(dem.co, 0, sizeof dem.co); memset(dem.attr_on, 2, sizeof dem.attr_on); memset(dem.attr_co, 0, sizeof dem.attr_co);
    memset(dem.tex2d, 0xFF, sizeof dem.tex2d); memset(dem.cube, 0xFF, sizeof dem.cube); memset(dem.samp, 0xFF, sizeof dem.samp);
    dem.unit = dem.prog = dem.vb = dem.ib = DEM_LA;
}
#endif
