import io
from pathlib import Path
import subprocess
import tempfile
import unittest
import wave

import imageio_ffmpeg

import numpy as np

from movie_audit import adjacent_changes, check_score, movie, PIXELS


class FrameAudit(unittest.TestCase):
    def test_cross_batch_freeze_cut_and_partial_last_batch(self):
        frames = np.repeat(np.array([255, 4, 4, 255, 0], dtype=np.uint8), PIXELS).reshape(-1, PIXELS)
        reference = np.abs(np.diff(frames.astype(np.int16), axis=0)).mean(axis=1)
        for batch in (1, 2, 3, 5, 32):
            values = adjacent_changes(io.BytesIO(frames.tobytes()), len(frames), batch)
            np.testing.assert_array_equal(values, reference)

    def test_partial_missing_and_extra_frames(self):
        for size in (PIXELS, PIXELS * 2 - 1, PIXELS * 2 + 1, PIXELS * 3):
            with self.assertRaises(ValueError):
                adjacent_changes(io.BytesIO(bytes(size)), 2)

    def test_continuous_tour_and_frozen_join(self):
        with tempfile.TemporaryDirectory() as folder:
            silence = Path(folder) / 'silence.wav'
            with wave.open(str(silence), 'wb') as audio:
                audio.setparams((2, 2, 48000, 0, 'NONE', 'not compressed'))
                audio.writeframes(bytes(4 * 48000 * 3))
            check_score(silence, 72, 24)
            # Three levels per frame keep consecutive values distinct after range conversion.
            levels = np.arange(72, dtype=np.uint8) * 3
            for freeze in (False, True):
                if freeze:
                    levels[32] = levels[31]
                clip = Path(folder) / f'tour-{freeze}.mov'
                subprocess.run([
                    imageio_ffmpeg.get_ffmpeg_exe(), '-nostdin', '-loglevel', 'error',
                    '-f', 'rawvideo', '-pixel_format', 'gray', '-r', '24', '-video_size', '224x96',
                    '-i', 'pipe:0', '-i', str(silence), '-c:v', 'rawvideo', '-c:a', 'pcm_s16le',
                    str(clip)], input=np.repeat(levels, PIXELS).tobytes(), check=True)
                if freeze:
                    with self.assertRaisesRegex(ValueError, 'frozen frame'):
                        movie(clip, 72, [32, 48], 24)
                else:
                    self.assertEqual(movie(clip, 72, [32, 48], 24), [])
