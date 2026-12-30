# SH4: DIEP_TYPESPECIFICPARAMS la 0x100, port ghi nham 0x200 (= DIEP_STARTDELAY) nen SetParameters(0x20000140) bi bo qua, muc rung luon 0.
# Dung: python3 va_rung_sh4.py <src>     (chay lai khong sao)
import sys, shutil
f = sys.argv[1] + '/src/win32/dinput.c'; s = open(f, encoding='utf-8').read()
a = 'if ((flags & 0x200) && ts && cb >= 4)'; b = '0x1 | 0x4 | 0x200;'
if a not in s: print('da va roi'); sys.exit()
shutil.copy(f, f + '.bak-20261224y'); assert s.count(b) == 2
s = s.replace(a, 'if ((flags & 0x100) && ts && cb >= 4)').replace(b, '0x1 | 0x4 | 0x100;')
open(f, 'w', encoding='utf-8').write(s); print('va xong')
