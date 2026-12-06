import shutil, os, re, subprocess
BASE='/tmp/lossdiag'
FIXED_BYTESIO='/tmp/bio-patch2/b/Modules/_io/bytesio.c'
def rd(p): return open(p).read()
def wr(p,s):
    os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w').write(s)

# --- critical_section.c: per-thread count of suspended-section events
def patch_cs(s):
    s=s.replace('''        if (c->_cs_mutex) {
            PyMutex_Unlock(c->_cs_mutex);''','''        if (c->_cs_mutex) {
            _dbg_cs_suspends_tls++;
            PyMutex_Unlock(c->_cs_mutex);''',1)
    assert '_dbg_cs_suspends_tls++' in s
    marker='_PyCriticalSection_SuspendAll(PyThreadState *tstate)'
    i=s.index(marker); j=s.rindex('\n\n',0,i)  # before the return-type line group
    decl='''
#ifdef Py_GIL_DISABLED
static _Py_thread_local Py_ssize_t _dbg_cs_suspends_tls = 0;
Py_ssize_t _dbg_cs_suspends(void) { return _dbg_cs_suspends_tls; }
#endif
'''
    return s[:j]+'\n'+decl+s[j:]

HELPERS='''
#include <unistd.h>
#include <stdio.h>
#include <stdlib.h>
extern Py_ssize_t _dbg_cs_suspends(void);
static void dbg_force_detach(void) { Py_BEGIN_ALLOW_THREADS usleep(300); Py_END_ALLOW_THREADS }
static Py_ssize_t dbg_benign = 0;
'''
def patch_bio_common(s):
    # helpers after the last #include
    k=[m.end() for m in re.finditer(r'^#include .*\n',s,re.M)][-1]
    s=s[:k]+HELPERS+s[k:]
    # snapshot after endpos computation
    old='    size_t endpos = (size_t)self->pos + len;\n'
    assert s.count(old)==1
    s=s.replace(old,old+'''    Py_ssize_t dbg_s0 = _dbg_cs_suspends();
    Py_ssize_t dbg_pos0 = self->pos, dbg_ss0 = self->string_size;
    Py_ssize_t dbg_sz0 = PyBytes_GET_SIZE(self->buf);
''',1)
    old='    /* Copy the data to the internal buffer, overwriting some of the existing\n       data if self->pos < self->string_size. */\n    memcpy('
    assert s.count(old)==1, s.count(old)
    chk='''    {
        Py_ssize_t dbg_ds = _dbg_cs_suspends() - dbg_s0;
        if (self->pos != dbg_pos0 || self->string_size != dbg_ss0) {
            fprintf(stderr, "LOCKLOSS suspensions_on_this_thread_during_write=%zd pos0=%zd pos_now=%zd ss0=%zd ss_now=%zd size_at_snapshot=%zd size_now=%zd len=%zd endpos=%zu\\n",
                    dbg_ds, dbg_pos0, self->pos, dbg_ss0, self->string_size, dbg_sz0, PyBytes_GET_SIZE(self->buf), (Py_ssize_t)len, endpos);
            abort();
        }
        if (dbg_ds > 0 && dbg_benign++ < 5) {
            fprintf(stderr, "SUSP-BENIGN suspensions=%zd (section dropped, nobody moved pos)\\n", dbg_ds);
        }
    }
'''
    s=s.replace(old,chk+old,1)
    return s

# arm A: unfixed + detection only
s=patch_bio_common(rd('/tmp/lossdiag/a/Modules/_io/bytesio.c'))
wr(BASE+'/armA/Modules/_io/bytesio.c',s)
wr(BASE+'/armA/Python/critical_section.c',patch_cs(rd(BASE+'/a/Python/critical_section.c')))
# arm C1: unfixed + detection + forced detach right after the old buffer is released
s1=s.replace('    Py_SETREF(self->buf, new_buf);\n','    Py_SETREF(self->buf, new_buf);\n    dbg_force_detach();\n',1)
assert s1!=s
wr(BASE+'/armC1/Modules/_io/bytesio.c',s1)
wr(BASE+'/armC1/Python/critical_section.c',patch_cs(rd(BASE+'/a/Python/critical_section.c')))
# arm C2: FIXED tree + detection + forced detach before every release of the old buffer
f=rd(FIXED_BYTESIO)
f=patch_bio_common(f)
n=f.count('Py_XDECREF(old_buf);')
f=f.replace('Py_XDECREF(old_buf);','dbg_force_detach(); Py_XDECREF(old_buf);')
print('C2 release sites wrapped:',n)
wr(BASE+'/armC2/Modules/_io/bytesio.c',f)
wr(BASE+'/armC2/Python/critical_section.c',patch_cs(rd(BASE+'/a/Python/critical_section.c')))
