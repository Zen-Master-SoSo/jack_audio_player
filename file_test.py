#  jack_audio_player/test.py
#
#  Copyright 2025 liyang <liyang@veronica>
#
import logging
from os.path import dirname, join
from threading import Timer
from time import sleep
from jack_audio_player import JackAudioPlayer

def stop():
	global player
	player.stop()


if __name__ == "__main__":
	global player
	logging.basicConfig(
		level = logging.DEBUG,
		format = "[%(filename)24s:%(lineno)4d] %(levelname)-8s %(message)s"
	)

	player = JackAudioPlayer()
	for filename in [
		'1-chan.wav',
		'2-chan.wav'
	]:
		logging.debug('Playing %s', filename)
		player.play_file(join(dirname(dirname(__file__)), 'res', filename))

	for filename in [
		'harley-stereo.wav',
		'harley-24bit-stereo.wav',
		'harley-mono.wav',
		'harley-24bit-mono.wav'
	]:
		logging.debug('Playing %s', filename)
		t = Timer(2.0, stop)
		t.start()
		player.play_file(join(dirname(dirname(__file__)), 'res', filename))
		while player.playing():
			sleep(0.25)
		sleep(0.5)


#  end jack_audio_player/test.py
