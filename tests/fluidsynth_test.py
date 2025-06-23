#  jack_audio_player/fluidsynth_test.py
#
#  Copyright 2025 liyang <liyang@veronica>
#
import os, sys, logging
import numpy as np
from time import sleep
from jack_audio_player import JackAudioPlayer
from jack_fluidsynth import JackFluidsynth


if __name__ == "__main__":
	logging.basicConfig(
		level = logging.DEBUG,
		format = "[%(filename)24s:%(lineno)4d] %(levelname)-8s %(message)s"
	)
	player = JackAudioPlayer(auto_connect = True)
	synth = JackFluidsynth()
	sfid = synth.sfload(os.path.join(os.path.dirname(__file__), 'res', 'tiny-tim.sf2'))
	synth.program_select(0, sfid, 0, 0)	# chan, sfid, bank, preset
	synth.noteon(0, 68, 80)
	left, right = synth.get_samples_dual_float(synth.samplerate * 2)
	synth.noteoff(0, 68)
	tail_left, tail_right = synth.get_samples_dual_float(synth.samplerate * 2)
	total_left = np.concatenate((left, tail_left))
	total_right = np.concatenate((right, tail_right))
	logging.debug('Left: %d samples, Right: %d samples', len(total_left), len(total_right))
	player.play_native_stereo(total_left, total_right)
	while player.playing():
		logging.debug('Still playing')
		sleep(0.25)


#  end jack_audio_player/fluidsynth_test.py
