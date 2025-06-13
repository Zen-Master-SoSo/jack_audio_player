#  jack_audio_player/__init__.py
#
#  Copyright 2025 liyang <liyang@veronica>
import sys, queue, logging
from math import floor
import jack
import numpy as np
import soundfile as sf


class JackAudioPlayer:

	BUFFER_SIZE	= 50

	def __init__(self, client_name = 'jack_player', auto_connect = True):
		self.client_name = client_name
		self.client = jack.Client(self.client_name, no_start_server=True)
		self.client.set_shutdown_callback(self.shutdown_callback)
		self.client.set_xrun_callback(self.xrun_callback)
		self.client.set_process_callback(self.process_callback)
		self.client.activate()
		self.client.get_ports()
		self.client.outports.register('left')
		self.client.outports.register('right')
		self.q = queue.Queue(maxsize = self.BUFFER_SIZE)
		self.native_dtype = np.dtype('float32')
		if auto_connect:
			self.auto_connect()
		self._playing = False

	def __enter__(self):
		return self

	def __exit__(self, exc_type, exc_value, traceback):
		pass

	def auto_connect(self):
		target_ports = self.client.get_ports(is_physical=True, is_input=True, is_audio=True)
		for source, target in zip(self.client.outports, target_ports):
			source.connect(target)

	def play_file(self, filename):
		timeout = self.client.blocksize * self.BUFFER_SIZE / self.client.samplerate
		with sf.SoundFile(filename) as soundfile:
			if soundfile.channels == 1:
				block_generator = soundfile.blocks(blocksize = self.client.blocksize,
					dtype = self.native_dtype, fill_value = 0)
				for data in block_generator:
					self.q.put((data, data), timeout = timeout)
			else:
				block_generator = soundfile.blocks(blocksize = self.client.blocksize,
					dtype = self.native_dtype, fill_value = 0)
				for data in block_generator:
					stereo_data = np.hsplit(data, 2)
					self.q.put((
						stereo_data[0].reshape(self.client.blocksize),
						stereo_data[1].reshape(self.client.blocksize)
					), timeout = timeout)
			self._playing = True

	def play_native_stereo(self, left, right):
		if len(left) != len(right):
			raise Exception("Both left and right channels must be the same length")
		chunk_len = self.client.blocksize
		for start in range(0, len(left), chunk_len):
			left_chunk = left[ start : start + chunk_len ]
			right_chunk = right[ start : start + chunk_len ]
			if len(left_chunk) < chunk_len:
				left_chunk = self.pad(left_chunk, chunk_len)
				right_chunk = self.pad(right_chunk, chunk_len)
			self.q.put( ( left_chunk, right_chunk ) )
		self._playing = True

	def play_native_interleaved(self, samples):
		chunk_len = self.client.blocksize * 2
		for start in range(0, len(samples), chunk_len):
			chunk = samples[ start : start + chunk_len ]
			if len(chunk) < chunk_len:
				chunk = self.pad(chunk, chunk_len)
			self.q.put( ( chunk[::2], chunk[1::2] ) )
		self._playing = True

	def play_int16_stereo(self, left, right):
		return self.play_native_stereo(self.int16_to_native(left), self.int16_to_native(right))

	def play_int16_interleaved(self, samples):
		return self.play_native_interleaved(self.int16_to_native(samples))

	def process_callback(self, frames):
		try:
			stereo_samples = self.q.get_nowait()
			for samples, port in zip(stereo_samples, self.client.outports):
				a = port.get_array()
				a[:] = samples
		except queue.Empty:
			self.zero_ports()
			self._playing = False
		except Exception as e:
			self.stop_callback(str(e))

	def stop_callback(self, msg = None):
		if msg is not None:
			print('There was an error: ' + msg, file=sys.stderr)
		self.zero_ports()
		self._playing = False
		raise jack.CallbackExit

	def zero_ports(self):
		for port in self.client.outports:
			port.get_array().fill(0)

	def playing(self):
		return self._playing

	def shutdown_callback(self, status, reason):
		"""
		The argument status is of type jack.Status.
		"""
		self.stop_callback('Server shutdown!')

	def xrun_callback(self, delayed_usecs):
		"""
		The callback argument is the delay in microseconds due to the most recent XRUN
		occurrence. The callback is supposed to raise CallbackExit on error.
		"""
		pass

	def pad(self, ar, chunk_len):
		return np.concatenate((ar, np.zeros(chunk_len - len(ar), dtype = self.native_dtype)))

	def int16_to_native(self, ar):
		scaled = ar / 32768
		return scaled.astype(self.native_dtype)


#  end jack_audio_player/__init__.py
