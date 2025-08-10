import sys
from shutil import which
from subprocess import Popen, PIPE, STDOUT, CalledProcessError, CompletedProcess
from threading import Thread

from typing import IO


def command_wrapper(cmd, stdout: IO = sys.stdout, stderr: IO = sys.stderr):

    cmd = which(cmd)
    if cmd is None:
        raise ValueError('Unable to find command `%s` in PATH' % (cmd,))

    def read_stream(instream: IO, outstream: IO):
        if instream is None or outstream is None:
            return
        while True:
            line = instream.readline()
            if not line:
                break
            outstream.write(line)
            outstream.flush()

    def run(argv):
        print(argv)
        proc = Popen(argv, stdout=PIPE, stderr=PIPE, universal_newlines=True)
        stdout_thread = Thread(target=read_stream, args=(proc.stdout, stdout))
        stdout_thread.start()
        stderr_thread = Thread(target=read_stream, args=(proc.stderr, stderr))
        stderr_thread.start()
        proc.wait()
        stdout_thread.join()
        stderr_thread.join()
        return proc

    def wrapper(*args, **kwargs):
        argv = [cmd]
        for k, v in kwargs.items():
            argv += ['-' + str(k), str(v)]
        argv += args
        return run(argv)

    return wrapper


if __name__ == '__main__':
    git = command_wrapper('git')
    r = git('stortus')

    grep = command_wrapper('grep')
    grep('-i', 'def', __file__, A=1)


