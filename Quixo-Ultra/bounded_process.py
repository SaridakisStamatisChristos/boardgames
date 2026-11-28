"""Bounded child execution with process-tree cleanup on timeout (POSIX/Windows)."""
import os, signal, subprocess

def run(args, *, timeout=None, **kwargs):
    if timeout is None:raise ValueError('Explicit timeout required')
    if kwargs.pop('capture_output',False):
        if 'stdout' in kwargs or 'stderr' in kwargs:raise ValueError('capture_output with stdout/stderr')
        kwargs.update(stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    if os.name=='posix':kwargs['start_new_session']=True
    elif os.name=='nt':kwargs['creationflags']=kwargs.get('creationflags',0)|subprocess.CREATE_NEW_PROCESS_GROUP
    p=subprocess.Popen(args,**kwargs)
    try:
        out,err=p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        if os.name=='posix':
            try:os.killpg(p.pid,signal.SIGKILL)
            except ProcessLookupError:pass
        elif os.name=='nt':
            # taskkill /T terminates descendants as well as the process leader.
            try:subprocess.run(['taskkill','/PID',str(p.pid),'/T','/F'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=10)
            except (OSError,subprocess.TimeoutExpired):pass
            if p.poll() is None:p.kill()
        else:p.kill()
        try:p.communicate(timeout=5)
        except subprocess.TimeoutExpired:
            if p.stdout:p.stdout.close()
            if p.stderr:p.stderr.close()
            if p.poll() is None:p.kill()
            p.wait(timeout=5)
        raise exc
    return subprocess.CompletedProcess(args,p.returncode,out,err)
