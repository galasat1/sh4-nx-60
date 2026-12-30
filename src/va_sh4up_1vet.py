# vet khung: moi 600 khung ghi 1 khung gom cac luot ve (bia, so lenh ve, kieu, texture la bia ve) + do GPU ms/khung bang timestamp
import os, shutil
H = os.path.expanduser('~/sh4_tg/src/d3d8/'); B = '.bak-20261230vet'
def va(f, *cap):
    p = H + f
    if not os.path.exists(p + B): shutil.copy(p, p + B)
    s = open(p + B, encoding='utf-8').read()
    for a, b in cap: assert s.count(a) == 1, (f, s.count(a), a); s = s.replace(a, b)
    open(p, 'w', encoding='utf-8').write(s); print('va', f)
va('d3d8.c', ('static void draw_setup(const uintptr_t *base, const GLuint *bufs, uint32_t up_stride) {\n', r'''int vet_bat; FILE *vet_f;  /* Me 30/12: vet khung */
static struct { uint32_t rt, ds, tx; int rhw, z, n, bl; } vet;
static void vet_xa(void) {
    if (!vet.n) return;
    Res *r = res_of(vet.rt), *d = res_of(vet.ds), *t = res_of(vet.tx);
    fprintf(vet_f, "  bia %08X %ux%u f%u ds %ux%u | rhw %d z %d tron %d | tex %08X %ux%u rt %d f%X | %d lenh\n", vet.rt, r ? r->w : 0, r ? r->h : 0, r ? r->fmt : 0,
            d ? d->w : 0, d ? d->h : 0, vet.rhw, vet.z, vet.bl, vet.tx, t ? t->w : 0, t ? t->h : 0, t ? t->is_rt : 0, t ? t->fmt : 0, vet.n);
    vet.n = 0;
}
void vet_ghi(const char *s) { if (vet_bat) { vet_xa(); fputs(s, vet_f); } }
void vet_khung(int k) {
    static int co = -1;
    if (co < 0) { FILE *f = fopen("sdmc:/config/lay_mau/vet.txt", "r"); co = f != NULL; if (f) fclose(f); if (co) vet_f = fopen("sdmc:/switch/sh4-nx/sh4-vet.log", "w"); }
    if (!co || !vet_f) return;
    if (vet_bat) { vet_xa(); fputs("HET KHUNG\n", vet_f); fflush(vet_f); vet_bat = 0; }
    extern unsigned me_canh(void);
    if (k % 600 == 0) { vet_bat = 1; fprintf(vet_f, "KHUNG %d canh %u\n", k, me_canh()); }
}
static void vet_ve(int rhw) {
    Res *t = res_of(dev->tex[0]); uint32_t tx = rhw || (t && t->is_rt) ? dev->tex[0] : 0; int z = dev->rs[7] != 0, bl = dev->rs[27] ? dev->rs[19] * 100 + dev->rs[20] : 0;
    if (vet.n && (vet.rt != dev->rt || vet.ds != dev->ds || vet.tx != tx || vet.rhw != rhw || vet.z != z || vet.bl != bl)) vet_xa();
    vet.rt = dev->rt; vet.ds = dev->ds; vet.tx = tx; vet.rhw = rhw; vet.z = z; vet.bl = bl; vet.n++;
}

static void draw_setup(const uintptr_t *base, const GLuint *bufs, uint32_t up_stride) {
'''), ('    shader_bind_for_draw(rhw, dev->vs, present);\n}', '    shader_bind_for_draw(rhw, dev->vs, present);\n    if (vet_bat) vet_ve(rhw);\n}'),
   ('METHOD(dev_CopyRects, 6) { return', 'METHOD(dev_CopyRects, 6) { Res *vs_ = res_of(ARG(1)), *vd_ = res_of(ARG(4)); if (vet_bat) { char b_[160]; snprintf(b_, sizeof b_, "  CHEP %08X %ux%u rt%d -> %08X %ux%u rt%d\\n", ARG(1), vs_ ? vs_->w : 0, vs_ ? vs_->h : 0, vs_ ? vs_->is_rt : 0, ARG(4), vd_ ? vd_->w : 0, vd_ ? vd_->h : 0, vd_ ? vd_->is_rt : 0); vet_ghi(b_); } return'),
   ('METHOD(dev_Clear, 7) {\n', 'extern int vet_bat; void vet_ghi(const char *s);\nMETHOD(dev_Clear, 7) {\n    if (vet_bat) { char b_[80]; snprintf(b_, sizeof b_, "  XOA co %u bia %08X\\n", ARG(3), dev->rt); vet_ghi(b_); }\n'),
   ('    rt_frame++;\n', '    rt_frame++;\n    { void vet_khung(int); vet_khung(rt_frame); }\n'))
va('gl.h', ('    X(PFNGLBLITFRAMEBUFFERPROC, glBlitFramebuffer) \\\n', '    X(PFNGLBLITFRAMEBUFFERPROC, glBlitFramebuffer) \\\n    X(PFNGLGENQUERIESPROC, glGenQueries) \\\n    X(PFNGLQUERYCOUNTERPROC, glQueryCounter) \\\n    X(PFNGLGETQUERYOBJECTUI64VPROC, glGetQueryObjectui64v) \\\n    X(PFNGLGETQUERYOBJECTIVPROC, glGetQueryObjectiv) \\\n') ,
   ('#define glBlitFramebuffer p_glBlitFramebuffer\n', '#define glBlitFramebuffer p_glBlitFramebuffer\n#define glGenQueries p_glGenQueries\n#define glQueryCounter p_glQueryCounter\n#define glGetQueryObjectui64v p_glGetQueryObjectui64v\n#define glGetQueryObjectiv p_glGetQueryObjectiv\n')) if 'glQueryCounter' not in open(H + 'gl.h' + (B if os.path.exists(H + 'gl.h' + B) else ''), encoding='utf-8').read() else print('gl.h co san query')
# GPU ms: moc cuoi khung truoc -> het phan ve game (truoc LSFG) va het khung; tru thoi gian GPU ranh khong duoc, nen la can tren
