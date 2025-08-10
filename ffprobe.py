#!/usr/bin/env python3
# vim:fileencoding=utf-8
import os
import re
import subprocess
from glob import glob
from distutils.spawn import find_executable

FFPROBE_STREAMS_REGEX = re.compile('\[STREAM\]\n(.*?)\n\[\/STREAM\]\n', re.DOTALL)

class FFProbe(object):

    def __init__(self, filepath):
        self.filepath = filepath
        self.streams = []
        self.ffprobe_path = find_executable('ffprobe')

        if self.ffprobe_path is None:
            raise FileNotFoundError('Unable to find ffprobe executable in PATH')

        if not os.path.isfile(filepath):
            raise FileNotFoundError(filepath)

        if os.name == 'nt':
            self.ffprobe_args = ['-show_streams "%s"' % self.filepath]
        else:
            self.ffprobe_args = ['-show_streams', self.filepath]

        proc_cmd = [self.ffprobe_path] + self.ffprobe_args
        with open(os.devnull, 'w') as devnull:
            probe_out = subprocess.check_output(proc_cmd, stderr=devnull)

        for stream_info in FFPROBE_STREAMS_REGEX.findall(probe_out.decode()):

            # create dict of stream attributes
            stream_attr = {}
            for line in stream_info.strip().split('\n'):
                a = line.split('=', 1)
                if len(a) > 1:
                    stream_attr[a[0].strip()] = a[1].strip()

            codec_type = stream_attr.get('codec_type', 'unknown')

            if codec_type == 'video':
                stream = FFProbeVideoStream(stream_attr)

            elif codec_type == 'audio':
                stream = FFProbeAudioStream(stream_attr)

            elif codec_type == 'subtitle':
                stream = FFProbeSubtitleStream(stream_attr)

            else:
                stream = FFProbeStream(stream_attr)

            self.streams.append(stream)

    @property
    def audio_streams(self):
        return [s for s in self.streams if isinstance(s, FFProbeAudioStream)]

    @property
    def video_streams(self):
        return [s for s in self.streams if isinstance(s, FFProbeVideoStream)]

    @property
    def subtitle_streams(self):
        return [s for s in self.streams if isinstance(s, FFProbeSubtitleStream)]

    def __repr__(self):
        return '\n\n'.join(str(s) for s in self.streams)

    def __str__(self):
        return self.__repr__()




class FFProbeStream(object):
    def __init__(self, attributes):
        self.attributes = attributes

    def __repr__(self):
        keylength = max(len(k) for k in self.__dict__)
        formatstr = '%-' + str(keylength + 2) + 's : %s'
        out = []
        out += [self.__class__.__name__]
        for k in sorted(self.__dict__.keys()):
            if k != 'attributes':
                out += [formatstr % (k, self.__dict__[k])]

        for k in sorted(self.attributes.keys()):
            out += [("\t" + formatstr) % (k, self.attributes[k])]
        return '\n'.join(out)

    def __str__(self):
        return self.__repr__()

    def __getitem__(self, index):
        if index in self.attributes:
            return self.attributes[index]
        else:
            return None

    def get(self, index, target_type=str, default=0):
        try:
            #print('trying to get index %s: %s' % (index, self.__dict__.get(index, default)))
            return target_type(self.attributes.get(index, default))
        except ValueError:
            return target_type()



class FFProbeVideoStream(FFProbeStream):
    def __init__(self, data):
        super(FFProbeVideoStream, self).__init__(data)
        self.resolution = (self.get('width', int), self.get('height', int))
        self.framerate  = self.get('avg_frame_rate', float)
        self.duration   = self.get('duration', float)
        self.bitrate    = self.get('bit_rate', int)
        self.codec      = self.get('codec_long_name', default='Unknown')
        self.codec_id   = self.get('codec_name', default='unknown')


class FFProbeAudioStream(FFProbeStream):
    def __init__(self, data):
        super(FFProbeAudioStream, self).__init__(data)
        self.bitrate    = self.get('bit_rate', int)
        self.channels   = self.get('channels', int)
        self.codec      = self.get('codec_long_name', default='Unknown')
        self.codec_id   = self.get('codec_name', default='unknown')


class FFProbeSubtitleStream(FFProbeStream):
    def __init__(self, data):
        super(FFProbeSubtitleStream, self).__init__(data)
        self.language = self.get('TAG:language', default='unk')
        self.codec_id   = self.get('codec_name', default='unknown')

