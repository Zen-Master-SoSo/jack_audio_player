#  jack_audio_player/test.py
#
#  Copyright 2025 liyang <liyang@veronica>
from os.path import dirname, join
from time import sleep
from jack_audio_player import JackAudioPlayer


if __name__ == "__main__":
	player = JackAudioPlayer()
	player.play_file(join(dirname(dirname(__file__)), 'res', '1-chan.wav'))
	player.play_file(join(dirname(dirname(__file__)), 'res', '2-chan.wav'))
	while player.playing():
		print('Still playing')
		sleep(0.25)


#  end jack_audio_player/test.py
