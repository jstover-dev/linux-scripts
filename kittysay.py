#!/usr/bin/env python3
import sys
import shutil
import subprocess

text = '''
　　　　　　　＿＿
 　　　　　／＞　 フ
 　　　　　|  _   _|  $MSG$
 　 　　　／`ミ T ノ   $MSG$
 　　 　 / 　　  |      $MSG$
 　　　 / ヽ　   ﾉ       $MSG$
　 　  |   |  |  |        $MSG$
 　／￣|   |　|　|
 　| (￣ヽ_ヽ_)__)
 　＼二つ
'''

def command_exists(cmd):
    return shutil.which(cmd) is not None

if __name__ == '__main__':
    if not sys.stdin.isatty():
        msg = sys.stdin.read().strip()
    elif len(sys.argv) > 1:
        msg = ' '.join(sys.argv[1:]).replace('\\n', '\n').replace('\\t', '\t')
    else:
        msg = "*meow*"


    maxlen = text.count('$MSG$')
    lines = msg.strip().split('\n')

    if len(lines) > maxlen:
        lines[maxlen - 1] = ' '.join(lines[maxlen - 1:])
        del lines[maxlen:]

    if len(lines) < maxlen:
        lines += [''] * (maxlen - len(lines))

    for line in lines:
        text = text.replace('$MSG$', line, 1)

    print(text)

