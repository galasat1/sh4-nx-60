# Me 30/12: moi lan doi phong game chep 4 anh GPU ve RAM (phong khi mat thiet bi - Switch khong bao gio mat) = 200-450 ms khung.
# Nay ban chep nam lai tren GPU, chi keo ve RAM khi game that su khoa (LockRect) de doc.
import os
p = os.path.expanduser('~/sh4_tg/src/d3d8/d3d8_res.c'); D = 'NX_ANH_3012'; t = open(p, encoding='utf-8').read()
if D in t: print('  da co anh'); raise SystemExit
def d(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80]); t = t.replace(a, b)
d('uint32_t res_surface(uint32_t w, uint32_t h, uint32_t fmt, int is_rt, int is_depth) {\n', '''/* NX_ANH_3012: anh (image surface) 32 bit chua co ban trong RAM: noi dung, neu co, nam o texture GPU cua no */
static int anh_gpu(const Res *r) {
    return !r->mem && !r->parent && r->kind == RES_SURFACE && !r->is_rt && !r->is_depth;
}
uint32_t res_surface(uint32_t w, uint32_t h, uint32_t fmt, int is_rt, int is_depth) {
''')
d('    if (!r->is_rt && !r->is_depth) r->mem = galloc(r->size);  /* image surfaces live in guest memory only */\n',
  '    if (!r->is_rt && !r->is_depth && fmt != FMT_A8R8G8B8 && fmt != FMT_X8R8G8B8) r->mem = galloc(r->size);\n')
d('''    if (!s->mem) s->mem = galloc(s->size);
    GLuint fb;
''', '''    const int moi = anh_gpu(s) && !s->tex;
    if (!s->mem) s->mem = galloc(s->size);
    if (moi) return;  /* anh chua ai ghi: toan so 0 nhu truoc */
    GLuint fb;
''')
d('    if (!dst || !dst->mem || dst->fmt != FMT_A8R8G8B8) return D3DERR_INVALIDCALL;\n',
  '    if (dst && anh_gpu(dst)) dst->mem = galloc(dst->size);\n    if (!dst || !dst->mem || dst->fmt != FMT_A8R8G8B8) return D3DERR_INVALIDCALL;\n')
d('        if (src->is_rt && dst->is_rt) {  /* GPU to GPU */\n',
  '        if ((src->is_rt || (anh_gpu(src) && src->tex)) && (dst->is_rt || anh_gpu(dst))) {  /* GPU to GPU */\n')
d('        if (src->is_rt) readback(src);\n        const Fmt *f = fmt_info(src->fmt);\n',
  '        if (src->is_rt || anh_gpu(src)) readback(src);\n        if (anh_gpu(dst)) readback(dst);\n        const Fmt *f = fmt_info(src->fmt);\n')
open(p, 'w', encoding='utf-8').write(t); print('  va anh')
