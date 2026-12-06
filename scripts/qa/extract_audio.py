import aud, sys
src, dst = sys.argv[sys.argv.index("--")+1:]
aud.Sound(src).resample(16000, False).rechannel(1).write(dst, rate=16000, channels=aud.CHANNELS_MONO, format=aud.FORMAT_S16, container=aud.CONTAINER_WAV)
print("AUDIO_OK", dst)
