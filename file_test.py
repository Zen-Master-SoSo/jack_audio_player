#  jack_audio_player/test.py
#
#  Copyright 2025 liyang <liyang@veronica>
#
import logging
from os.path import dirname, join
from time import sleep
from jack_audio_player import JackAudioPlayer


if __name__ == "__main__":

	logging.basicConfig(
		level = logging.DEBUG,
		format = "[%(filename)24s:%(lineno)4d] %(levelname)-8s %(message)s"
	)

	player = JackAudioPlayer()
	for filename in [
		'1-chan.wav',
		'2-chan.wav',
		'harley-stereo.wav',
		'harley-24bit-stereo.wav',
		'harley-mono.wav',
		'harley-24bit-mono.wav'
	]:
		logging.debug('Playing %s', filename)
		player.play_file(join(dirname(dirname(__file__)), 'res', filename))
	sleep(0.05)
	player.stop()


#  end jack_audio_player/test.py
