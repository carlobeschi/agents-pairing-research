import sys,resource,ctypes as c,math,itertools,collections,array,bisect,random,heapq,io,json,time,functools
resource.setrlimit(resource.RLIMIT_AS,(768<<20,768<<20))
resource.setrlimit(resource.RLIMIT_CPU,(32,33))
lib=c.CDLL('libseccomp.so.2')
lib.seccomp_init.restype=c.c_void_p
ctx=c.c_void_p(lib.seccomp_init(0x50001))
for name in 'read write brk mmap munmap mremap mprotect madvise exit exit_group clock_gettime getrandom futex rt_sigreturn sigaltstack rt_sigaction rt_sigprocmask getpid gettid'.split():
 nr=lib.seccomp_syscall_resolve_name(name.encode())
 if nr<0 or lib.seccomp_rule_add(ctx,0x7fff0000,nr,0):raise RuntimeError(name)
if lib.seccomp_load(ctx):raise RuntimeError('seccomp unavailable')
src,inputs=json.load(sys.stdin)
code=compile(src,'submission','exec')
for s in inputs:
 sys.stdin=io.TextIOWrapper(io.BytesIO(s.encode()))
 sys.stdout=io.TextIOWrapper(io.BytesIO())
 start=time.process_time();err=""
 try:exec(code,{'__name__':'__main__'})
 except SystemExit:pass
 except Exception as exc:err=type(exc).__name__;sys.stdout=io.TextIOWrapper(io.BytesIO())
 sys.stdout.flush()
 print(json.dumps([time.process_time()-start,sys.stdout.buffer.getvalue().decode(errors="replace"),err]),file=sys.__stdout__,flush=True)
