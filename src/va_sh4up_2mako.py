# SH4: MAKO Scaler (GPL-3.0-or-later, github.com/eugeniosegala/MAKO) dua khung game (1366x768 hay thap hon) ve co man hinh, thay blit tuyen tinh. Khung nay cung la dau vao LSFG. sdmc:/switch/sh4-nx/mako.txt = "0" thi tat.
import os, shutil, re
p = os.path.expanduser('~/sh4_tg/src/d3d8/lsfg_sh4.c'); s = open(p, encoding='utf-8').read(); assert 'mako_chay' not in s
mk = open('/mnt/c/port/AI_Workspace/work/va_them3012_zzmako.py', encoding='utf-8').read(); g = mk[mk.index('float mkL('):mk.index(')GLSL";', mk.index('float mkL('))]
g = g.replace('vec2 pos = fragTexCoord * uSize - 0.5', 'vec2 pos = gl_FragCoord.xy * uTi - 0.5')
fs = '#version 330\nuniform sampler2D texture0;\nuniform vec2 uSize, uTi;\nout vec4 finalColor;\n' + g
c = '\n'.join('    "%s\\n"' % l.replace('\\', '\\\\').replace('"', '\\"') for l in fs.split('\n') if l.strip())
C = '''/* ---- MAKO Scaler (Me 30/12) ---- */
static const char mako_fs[] =
''' + c + ''';
static const char mako_vs[] = "#version 330\\nvoid main() { vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0); }\\n";
static GLuint mk_prog, mk_tex, mk_fbo, mk_vao; static GLint mk_size, mk_ti; static int mk_w, mk_h, mk_st;
static int mako_chay(GLuint tex, int w, int h, int dw, int dh) {
    if (!mk_st) {
        FILE *q = fopen("sdmc:/switch/sh4-nx/mako.txt", "r"); int c = q ? fgetc(q) : '1'; if (q) fclose(q);
        mk_st = -1;
        if (c != '0') {
            const char *src[2] = {mako_vs, mako_fs}; GLint ok = 0; mk_prog = glCreateProgram();
            for (int i = 0; i < 2; i++) { GLuint o = glCreateShader(i ? GL_FRAGMENT_SHADER : GL_VERTEX_SHADER); glShaderSource(o, 1, &src[i], NULL); glCompileShader(o);
                glGetShaderiv(o, GL_COMPILE_STATUS, &ok); if (!ok) { char l[600] = ""; glGetShaderInfoLog(o, sizeof l, NULL, l); say("MAKO shader %d loi: %s", i, l); } glAttachShader(mk_prog, o); }
            glLinkProgram(mk_prog); glGetProgramiv(mk_prog, GL_LINK_STATUS, &ok);
            if (ok) { mk_size = glGetUniformLocation(mk_prog, "uSize"); mk_ti = glGetUniformLocation(mk_prog, "uTi"); glGenVertexArrays(1, &mk_vao); glGenFramebuffers(1, &mk_fbo); mk_st = 1; }
        }
        say("MAKO %s: %dx%d -> %dx%d", mk_st == 1 ? "BAT" : "TAT", w, h, dw, dh);
    }
    if (mk_st != 1) return 0;
    glActiveTexture(GL_TEXTURE0);
    if (mk_w != dw || mk_h != dh) {
        if (!mk_tex) glGenTextures(1, &mk_tex);
        glBindTexture(GL_TEXTURE_2D, mk_tex);
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, dw, dh, 0, GL_RGBA, GL_UNSIGNED_BYTE, NULL);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAX_LEVEL, 0); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR);
        mk_w = dw; mk_h = dh;
    }
    static GLuint smp; if (!smp) { glGenSamplers(1, &smp); glSamplerParameteri(smp, GL_TEXTURE_MIN_FILTER, GL_LINEAR); glSamplerParameteri(smp, GL_TEXTURE_MAG_FILTER, GL_LINEAR);
        glSamplerParameteri(smp, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE); glSamplerParameteri(smp, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE); }
    glBindFramebuffer(GL_FRAMEBUFFER, mk_fbo);
    glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, mk_tex, 0);
    static const GLenum tat[] = {GL_DEPTH_TEST, GL_BLEND, GL_CULL_FACE, GL_STENCIL_TEST, GL_SCISSOR_TEST, GL_POLYGON_OFFSET_FILL};
    for (int i = 0; i < 6; i++) glDisable(tat[i]);
    p_glColorMask(1, 1, 1, 1); p_glPolygonMode(GL_FRONT_AND_BACK, GL_FILL); p_glViewport(0, 0, dw, dh);
    p_glUseProgram(mk_prog); p_glBindVertexArray(mk_vao); p_glBindSampler(0, smp); p_glBindTexture(GL_TEXTURE_2D, tex);
    glUniform2f(mk_size, w, h); glUniform2f(mk_ti, (float)w / dw, (float)h / dh);
    glDrawArrays(GL_TRIANGLES, 0, 3);
    return 1;
}

int sh4_lsfg_present('''
def d(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
d('int sh4_lsfg_present(', C)
d('    if (state == 1) {\n        LswPlan p', '    if (state == 1 && mako_chay(tex, w, h, dw, dh)) { fbo = mk_fbo; tex = mk_tex; w = dw; h = dh; }\n    if (state == 1) {\n        LswPlan p')
open(p, 'w', encoding='utf-8').write(s); print('va mako sh4')
